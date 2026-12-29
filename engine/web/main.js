import { THREE, group, box, ball, mat, glow, rng } from './kit.js';
import { makeCharacter, pose } from './chars.js';
import { makeProp, SMALL } from './props.js';
import { makeSet, isIndoor, SKY, WALL } from './sets.js';

const W = 1080, H = 1920, RW = 810, RH = 1440; // 3D at 75%, captions drawn at full size
const FOV = 34, TAN = Math.tan(FOV / 2 * Math.PI / 180), ASPECT = W / H;
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const SPOTS = { left: [-.95, 0], center: [0, 0], right: [.95, 0], back_left: [-1, -1.6], back_right: [1, -1.6], front_left: [-.7, 1.2], front_right: [.7, 1.2] };

const out = document.createElement('canvas'); out.width = W; out.height = H; document.body.appendChild(out);
const g2 = out.getContext('2d');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(RW, RH, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping;
const camera = new THREE.PerspectiveCamera(FOV, ASPECT, .1, 120);

let story, timeline, current = null;

function background(set, time) {
  const c = document.createElement('canvas'); c.width = 270; c.height = 480;
  const g = c.getContext('2d'), r = rng('sky' + set);
  const gr = g.createLinearGradient(0, 0, 0, 330); gr.addColorStop(0, SKY[time][0]); gr.addColorStop(1, SKY[time][1]);
  g.fillStyle = gr; g.fillRect(0, 0, 270, 480);
  if (time === 'night') {
    g.fillStyle = '#fff'; for (let i = 0; i < 90; i++) { g.globalAlpha = .4 + r() * .6; g.fillRect(r() * 270, r() * 260, 1.5, 1.5); } g.globalAlpha = 1;
    g.fillStyle = '#fff3c4'; g.beginPath(); g.arc(205, 75, 24, 0, 7); g.fill(); g.fillStyle = SKY.night[0]; g.beginPath(); g.arc(216, 67, 21, 0, 7); g.fill();
  } else {
    if (time === 'sunset') { g.fillStyle = 'rgba(255,225,150,.9)'; g.beginPath(); g.arc(70, 190, 34, 0, 7); g.fill(); }
    g.fillStyle = time === 'day' ? '#fff' : 'rgba(255,205,190,.8)';
    for (let i = 0; i < 5; i++) { const x = r() * 270, y = 40 + i * 42 + r() * 20; for (const [dx, dy, rr] of [[0, 0, 15], [16, -6, 18], [34, 1, 13]]) { g.beginPath(); g.arc(x + dx, y + dy, rr, 0, 7); g.fill(); } g.fillRect(x, y, 34, 14); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function lights(scene, set, time) {
  const indoor = isIndoor(set);
  const P = {
    day: { sky: '#fff6e8', gnd: '#b09a90', hemi: 1.7, sun: '#fff0d0', k: 1.7, pos: [3.5, 7, 4.5], fill: .5 },
    sunset: { sky: '#ffd4cc', gnd: '#80688a', hemi: 1.45, sun: '#ffac6a', k: 1.7, pos: [5.5, 4, 3.5], fill: .6 },
    night: { sky: '#a4b0f8', gnd: '#46406c', hemi: 1.3, sun: '#a8c0ff', k: 1.3, pos: [-3.5, 7, 4], fill: 1.1, warm: '#ffc49a' },
  }[time];
  scene.add(new THREE.HemisphereLight(P.sky, P.gnd, P.hemi));
  const sun = new THREE.DirectionalLight(P.sun, P.k);
  sun.position.set(...P.pos); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 7, bottom: -5, near: 1, far: 22 });
  sun.shadow.radius = 3; sun.shadow.bias = -.0005; sun.shadow.normalBias = .03;
  scene.add(sun);
  const fill = new THREE.DirectionalLight(P.warm || '#ffe8e0', P.fill); fill.position.set(-2, 2, 6); scene.add(fill);
  if (time === 'night' || (indoor && time === 'sunset') || set === 'basement') {
    const lamp = new THREE.PointLight('#ffb45a', time === 'day' ? 4 : 11, 10, 1.6); lamp.position.set(-1.6, 3.0, -1.6); scene.add(lamp);
  }
}

// ---------- shot construction ----------
function build(i) {
  const shot = story.shots[i], tl = timeline.shots.find(s => s.id === shot.id);
  const dur = tl.end - tl.start;
  const scene = new THREE.Scene();
  const env = makeSet(shot.set, shot.time); scene.add(env);
  scene.background = isIndoor(shot.set) ? new THREE.Color('#554466') : background(shot.set, shot.time);
  lights(scene, shot.set, shot.time);
  const anims = []; env.traverse(o => { if (o.userData.fly || o.userData.wave) anims.push(o); });

  // props
  const tables = {};
  for (const p of shot.props) if (p.type === 'table') tables[p.spot] = .88 * p.scale;
  const holders = shot.actors.filter(a => a.action === 'hold');
  const props = shot.props.map((p, k) => {
    const obj = makeProp(p.type, p.color); scene.add(obj);
    const [sx, sz] = SPOTS[p.spot];
    let x = sx, z = sz, y = 0, s = p.scale;
    const actorHere = shot.actors.find(a => a.spot === p.spot);
    const holder = SMALL.has(p.type) && holders.find(a => a.spot === p.spot);
    if (holder) return { id: p.id, obj, heldBy: holder.id, s: s * .7 };
    if (SMALL.has(p.type) && tables[p.spot]) y = tables[p.spot];
    else if (SMALL.has(p.type) && !actorHere && p.type !== 'bucket' && p.type !== 'box') {
      y = .55; const st = group(scene, x, 0, z); box(st, .72, .1, .62, '#a8704a', 0, .5, 0); box(st, .16, .46, .16, '#8a5636', 0, .23, 0); box(st, .5, .06, .44, '#8a5636', 0, .03, 0);
    }
    // an actor on the same spot stands beside the prop (but sits / lies on it)
    const on = actorHere && ((p.type === 'chair' && actorHere.action === 'sit') || (p.type === 'bed' && ['lie_down', 'sit'].includes(actorHere.action)));
    if (actorHere && !on) { x += sx > 0 ? .7 : -.7; z -= .5; }
    if (p.type === 'door' || p.type === 'gate') z -= .25;
    // two props on one spot sit side by side
    const twins = shot.props.slice(0, k).filter(q => q.spot === p.spot && !(q.type === 'table' && SMALL.has(p.type))).length;
    x += twins * .7; z += twins * .25;
    obj.position.set(x, y, z); obj.scale.setScalar(s);
    obj.traverse(o => { if (o.userData.anim) anims.push(o); });
    return { id: p.id, obj, type: p.type, s };
  });

  // actors
  const actors = shot.actors.map((a, k) => {
    const def = story.cast.find(c => c.id === a.id);
    const rig = makeCharacter(def);
    if (a.tint) rig.tint(a.tint);
    const holder = group(scene); holder.add(rig.root);
    let [x, z] = SPOTS[a.spot];
    const bed = shot.props.find(p => p.type === 'bed' && p.spot === a.spot);
    if (a.action === 'sit' && !bed && !shot.props.some(p => p.type === 'chair' && p.spot === a.spot)) {
      const ch = makeProp('chair', '#c9763c'); ch.scale.setScalar(def.scale); ch.position.set(0, 0, -.05); holder.add(ch);
      ch.userData.ownChair = true;
    }
    return { a, def, rig, holder, x, z, ph: k * 2.1 + def.id.length, bed, prevBlink: false };
  });
  for (const A of actors) {
    let yaw = { camera: 0, left: -.9, right: .9, away: PI }[A.a.facing];
    if (yaw === undefined) {
      const other = actors.find(o => o.a.id === A.a.facing);
      yaw = other && other !== A ? clamp(Math.atan2(other.x - A.x, other.z - A.z), -.9, .9) : 0;
    }
    if (A.a.action === 'lie_down') yaw = 0;
    if (A.a.action === 'sit' && A.a.facing === 'camera') yaw = A.x > 0 ? -.6 : .6; // so the chair shows
    A.yaw = yaw;
    const chair = shot.props.find(p => p.type === 'chair' && p.spot === A.a.spot);
    if (chair && A.a.action === 'sit') { const obj = props.find(p => p.id === chair.id).obj; obj.rotation.y = yaw; }
  }
  for (const p of props) if (p.heldBy) actors.find(A => A.a.id === p.heldBy).held = p;
  for (const A of actors) if (A.a.action === 'hold' && !A.held) { // nothing to hold: a wrapped parcel
    const obj = group(scene); box(obj, .55, .42, .42, '#ff6b8a', 0, .21, 0); box(obj, .12, .44, .44, '#ffd23f', 0, .21, 0); box(obj, .2, .12, .2, '#ffd23f', 0, .47, 0, { ry: .7 });
    A.held = { obj, s: 1 };
  }

  const S = { i, shot, tl, dur, scene, actors, props, anims, shadows: [], seed: rng(shot.id)() * 100 };
  frameCamera(S);
  for (const A of actors) if (A.a.action === 'shadow_act') S.shadows.push(makeShadow(S, A));
  if (shot.effect === 'fog') {
    const night = shot.time === 'night', fc = night ? '#5a62a0' : shot.time === 'sunset' ? '#e0a8b0' : '#e8eef4';
    scene.fog = new THREE.Fog(fc, S.dist * .9, S.dist + 14);
    const r = rng('fog' + shot.id), fm = new THREE.MeshBasicMaterial({ color: fc, transparent: true, opacity: .13, depthWrite: false });
    for (let k = 0; k < 26; k++) { const m = ball(scene, .6 + r() * .6, fm, -4 + r() * 8, .05, -2.6 + r() * 4.6, { s: [1.5, .3, 1], cast: false }); m.userData.drift = { x: m.position.x, k }; anims.push(m); }
  }
  return S;
}

// Flat dark double of the actor that does something else behind them.
function makeShadow(S, A) {
  const rig = makeCharacter(A.def);
  const dark = new THREE.MeshBasicMaterial({ color: '#160e2c', fog: false, toneMapped: false });
  rig.root.traverse(o => { if (o.isMesh) { o.material = dark; o.castShadow = o.receiveShadow = false; } });
  const flat = group(S.scene); flat.add(rig.root); flat.scale.set(1, 1, .02);
  for (const s of [-1, 1]) ball(rig.head, .085, new THREE.MeshBasicMaterial({ color: '#ffffff', toneMapped: false }), s * .17, -.02, .62, { s: [1, 1.3, 1], cast: false });
  // stand it on whichever side has more room, as seen from the camera
  const side = shadowSide(S.actors, A), k = SHADOW[S.shot.camera.framing];
  const z = A.z - 1.1;
  const depth = (S.cam.z - z) / (S.cam.z - A.z); // keep the screen offset the same despite being farther away
  flat.position.set(S.cam.x + (A.x + side * k.dx - S.cam.x) * depth, k.y, z);
  // a dark pool links the shadow to its owner's feet
  const from = V(A.x, .016, A.z), to = V(flat.position.x, .016, z), d = to.clone().sub(from);
  const strip = box(S.scene, .34, .006, d.length(), dark, (from.x + to.x) / 2, .016, (from.z + to.z) / 2, { r: 0, cast: false });
  strip.rotation.y = Math.atan2(d.x, d.z);
  const acts = ['wave', 'cheer', 'point', 'jump'];
  const act = acts[Math.floor(rng('sh' + S.shot.id + A.a.id)() * 4)];
  return { rig, act, size: k.s * A.def.scale, side };
}

function place(S, t) {
  for (const A of S.actors) {
    const { a, rig, holder, def } = A;
    const lift = pose(rig, a.action, t, a.emotion, A.ph);
    let x = A.x, z = A.z, y = lift * def.scale;
    rig.root.rotation.set(0, 0, 0); rig.root.position.set(0, 0, 0);
    holder.rotation.y = A.yaw;
    if (a.action === 'walk' || a.action === 'run') { // travel a little along the facing direction
      const d = (t / S.dur - .5) * (a.action === 'run' ? 1.4 : .8);
      x += Math.sin(A.yaw) * d; z += Math.cos(A.yaw) * d;
    }
    if (a.action === 'sit') y = A.bed ? .2 : 0;
    if (a.action === 'lie_down' || a.action === 'fall') {
      const k = a.action === 'fall' ? smooth((t - .25) / .7) : 1;
      const dir = A.x > 0 ? 1 : -1; // head ends up toward the outside
      rig.root.rotation.z = -dir * k * PI / 2;
      // pivot near the body's middle so it stays on its spot
      rig.root.position.set(-dir * k * 1.15 * def.scale, k * (A.bed && a.action === 'lie_down' ? 1.15 : .46) * def.scale + (a.action === 'fall' && t > .95 ? Math.abs(Math.sin((t - .95) * 12)) * .1 * Math.exp(-(t - .95) * 6) : 0), 0);
    }
    holder.position.set(x, y, z);
    if (A.held) {
      const o = A.held.obj, f = .62 * def.scale;
      o.position.set(x + Math.sin(A.yaw) * f, y + .82 * def.scale, z + Math.cos(A.yaw) * f); o.rotation.y = A.yaw; o.scale.setScalar(A.held.s * def.scale);
    }
  }
}

const SHADOW = { close: { dx: .76, s: .8, y: .85 }, medium: { dx: .85, s: 1.1, y: .2 }, wide: { dx: .95, s: 1.3, y: 0 } };
const shadowSide = (actors, A) => actors.length === 1 ? (A.x > .3 || A.def.hair === 'ponytail' ? -1 : 1) : (A.x < 0 ? -1 : 1);
const TIGHTEST = { push_in: .93, pull_out: .9, pan_left: .9, pan_right: .9, orbit: .95 }; // how close the camera move gets
const FEET = .77; // screen height (from the top) of the ground line in medium and wide shots

function frameCamera(S) {
  const { shot, actors, props } = S;
  const { framing, target, move } = shot.camera;
  place(S, Math.min(S.dur * .6, 1.6));
  S.scene.updateMatrixWorld(true);
  const tA = actors.find(A => A.a.id === target), tP = props.find(p => p.id === target);
  const headOf = A => A.rig.head.getWorldPosition(V());
  const boxOf = o => new THREE.Box3().setFromObject(o);
  const lying = A => A.a.action === 'lie_down' || A.a.action === 'fall';
  const pitch = framing === 'wide' ? .12 : framing === 'medium' ? .09 : .05;
  let visH, aim;
  const propOnly = !actors.length && tP && framing === 'medium';
  if ((framing === 'close' && (tA || tP)) || propOnly) { // frame the one target
    let focus, faceAt;
    if (tA) {
      focus = headOf(tA); faceAt = .39; visH = 2.5 * Math.max(.85, tA.def.scale);
      if (lying(tA)) { visH = Math.max(visH, 3 / ASPECT); focus = boxOf(tA.holder).getCenter(V()); faceAt = .5; }
      if (tA.a.action === 'shadow_act') visH = Math.max(visH, 4.6 / (TIGHTEST[move] || 1)); // room for the silhouette
    } else {
      const b = boxOf(tP.obj), bs = b.getSize(V());
      focus = b.getCenter(V()); faceAt = .46;
      const fit = Math.max(bs.y / .42, bs.x / .8 / ASPECT);
      visH = propOnly ? clamp(fit * 1.45, 3.8, 8) : clamp(fit, 2.2, 6);
    }
    aim = V(focus.x, focus.y - (.5 - faceAt) * visH, focus.z);
  } else { // every listed actor and prop stays in frame, standing on the FEET line
    const items = actors.map(A => {
      if (lying(A)) { const b = boxOf(A.holder); return { x: (b.min.x + b.max.x) / 2, half: (b.max.x - b.min.x) / 2, z: A.z, top: b.max.y }; }
      const travel = A.a.action === 'run' ? .45 : A.a.action === 'walk' ? .25 : 0;
      return { x: A.x, half: .56 * A.def.scale + travel, z: A.z, top: 2.6 * A.def.scale };
    });
    for (const p of props) if (!p.heldBy) { const b = boxOf(p.obj); items.push({ x: (b.min.x + b.max.x) / 2, half: (b.max.x - b.min.x) / 2, z: (b.min.z + b.max.z) / 2, top: b.max.y }); }
    for (const A of actors) if (A.a.action === 'shadow_act') {
      const k = SHADOW[framing];
      items.push({ x: A.x + shadowSide(actors, A) * k.dx, half: .55 * k.s * A.def.scale, z: A.z, top: k.y + 2.6 * k.s * A.def.scale });
    }
    const lo = Math.min(...items.map(o => o.x - o.half)), hi = Math.max(...items.map(o => o.x + o.half));
    const cx = items.length ? (lo + hi) / 2 : 0, z0 = tA ? tA.z : tP ? tP.obj.position.z : 0;
    let dist = { wide: 5.4, medium: 4.2, close: 3.6 }[framing] / (2 * TAN);
    for (const o of items) dist = Math.max(dist, (Math.abs(o.x - cx) + o.half + .06) / (TAN * ASPECT) + o.z - z0);
    visH = Math.max(dist / (TIGHTEST[move] || 1) * 2 * TAN, ...items.map(o => o.top / .7));
    visH = Math.min(visH, 13);
    let y = (FEET - .5) * visH;
    for (const A of actors) { // nobody's face behind the captions (low poses such as sit or lie_down)
      const chin = headOf(A).y - .4 * A.def.scale;
      y = Math.min(y, chin + (.62 - .5) * visH);
    }
    aim = V(cx, y, z0);
  }
  const dist = visH / (2 * TAN);
  S.aim = aim; S.dist = dist; S.pitch = pitch; S.visH = visH;
  // turn a little if something stands between the camera and the target; hide it as a last resort
  const targetObj = tA ? tA.holder : tP?.obj;
  const at = yaw => V(aim.x + Math.sin(yaw) * Math.cos(pitch) * dist, aim.y + Math.sin(pitch) * dist, aim.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  S.yaw = 0;
  if (targetObj) {
    const blockers = [...actors.map(A => A.holder), ...props.filter(p => !p.heldBy).map(p => p.obj)].filter(o => o !== targetObj);
    const b = new THREE.Box3().setFromObject(targetObj), bc = b.getCenter(V());
    const points = tA ? [headOf(tA), headOf(tA).add(V(0, -.8, 0))] : [bc, V(bc.x, b.max.y - .1, bc.z)];
    const ray = new THREE.Raycaster();
    const hits = yaw => { const p = at(yaw), found = new Set(); for (const q of points) { const d = q.clone().sub(p), len = d.length(); ray.set(p, d.normalize()); ray.far = len - .35; for (const o of blockers) if (ray.intersectObject(o, true).length) found.add(o); } return found; };
    const yaws = [0, .22, -.22, .42, -.42];
    const clear = yaws.find(y => !hits(y).size);
    if (clear === undefined) { for (const o of hits(0)) if (props.some(p => p.obj === o)) o.visible = false; } else S.yaw = clear;
  }
  S.cam = at(S.yaw);
}

function update(S, T) {
  const t = T - S.tl.start, p = clamp(t / S.dur), e = smooth(p) * .7 + p * .3;
  place(S, t);
  const word = timeline.words.find(w => T >= w.start && T < w.end);
  // pop-in
  const k = clamp(t / .32), pop = k < 1 ? 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2 : 1;
  for (const A of S.actors) {
    A.rig.root.scale.setScalar(A.def.scale * (.82 + .18 * pop));
    const blink = (t + A.ph * .73) % 3.1 < .13;
    const open = word && A.def.role === 'narrator' ? [1, .55, 0, .8][Math.floor((T - word.start) / .085) % 4] : 0;
    A.rig.face(A.a.emotion, blink, open);
  }
  for (const sh of S.shadows) {
    pose(sh.rig, sh.act, t * .85 + 1.7, 'neutral', 1);
    if (sh.act === 'point' && sh.side < 0) { sh.rig.armL.rotation.copy(sh.rig.armR.rotation); sh.rig.armL.rotation.z *= -1; sh.rig.armR.rotation.set(0, 0, .1); }
    const grow = .9 + .1 * smooth(t / .8);
    sh.rig.root.scale.setScalar(sh.size * grow);
    sh.rig.root.rotation.z = Math.sin(t * 2.2) * .08;
    sh.rig.face('neutral', false, 0);
  }
  for (const o of S.anims) {
    if (o.userData.anim) o.userData.anim(T);
    else if (o.userData.wave) o.scale.z = 1 + .6 * Math.sin(T * 1.6 + o.userData.wave * 1.7), o.position.x = Math.sin(T * .7 + o.userData.wave) * .5;
    else if (o.userData.drift) o.position.x = o.userData.drift.x + Math.sin(T * .35 + o.userData.drift.k) * .8;
    else if (o.userData.fly) o.scale.setScalar(.6 + .8 * Math.abs(Math.sin(T * 1.7 + o.userData.fly)));
  }
  for (const pr of S.props) if (pr.obj && !pr.heldBy) {
    pr.obj.scale.setScalar(pr.s * (.7 + .3 * pop));
    if (pr.type === 'balloon') pr.obj.rotation.z = Math.sin(T * 1.4) * .07;
    if (pr.id === S.shot.camera.target) pr.obj.rotation.z = Math.sin(t * 9) * .045 * Math.max(0, Math.sin(t * 2.3)); // a little wiggle
  }
  // camera
  const { move } = S.shot.camera;
  let dist = S.dist, yaw = S.yaw, dx = 0, sx = 0, sy = 0;
  if (move === 'push_in') dist *= 1.13 - .2 * e;
  if (move === 'pull_out') dist *= .9 + .2 * e;
  if (move === 'static') dist *= 1.015 - .03 * p;
  const span = S.visH * ASPECT;
  if (move === 'pan_left') dx = span * (.05 - .1 * e);
  if (move === 'pan_right') dx = span * (-.05 + .1 * e);
  if (move === 'orbit') yaw += -.24 + .48 * e;
  if (move === 'shake') { const a = .012 * S.visH; sx = a * (Math.sin(t * 43) + .5 * Math.sin(t * 71)); sy = a * (Math.sin(t * 53 + 1) + .5 * Math.sin(t * 89)); }
  dist *= 1.07 - .07 * pop;
  const drift = .006 * S.visH; // handheld
  sx += drift * Math.sin(T * 1.3 + S.seed); sy += drift * .7 * Math.sin(T * 1.9 + S.seed * 2);
  const aim = S.aim;
  camera.position.set(aim.x + dx + sx + Math.sin(yaw) * Math.cos(S.pitch) * dist, aim.y + sy + Math.sin(S.pitch) * dist, aim.z + Math.cos(yaw) * Math.cos(S.pitch) * dist);
  if (isIndoor(S.shot.set)) camera.position.x = clamp(camera.position.x, -5.5, 5.5);
  camera.lookAt(aim.x + dx + sx * .4, aim.y + sy * .4, aim.z);
}

// ---------- 2D overlay ----------
function effects(S, T) {
  const t = T - S.tl.start, fx = S.shot.effect, r = rng('fx' + S.shot.id);
  if (fx === 'speed_lines') {
    const frame = Math.floor(T * 15), q = rng('sl' + frame);
    g2.fillStyle = 'rgba(255,255,255,.75)';
    for (let i = 0; i < 46; i++) {
      const a = (i + q()) / 46 * PI * 2, inner = 620 + q() * 260, cx = 540, cy = 820, w = .006 + q() * .012;
      g2.beginPath(); g2.moveTo(cx + Math.cos(a) * inner * .8, cy + Math.sin(a) * inner * 1.2);
      g2.lineTo(cx + Math.cos(a - w) * 1500, cy + Math.sin(a - w) * 1500); g2.lineTo(cx + Math.cos(a + w) * 1500, cy + Math.sin(a + w) * 1500); g2.fill();
    }
  }
  if (fx === 'flash' && t < .45) { g2.fillStyle = `rgba(255,252,240,${(1 - t / .45) ** 1.5})`; g2.fillRect(0, 0, W, H); }
  if (fx === 'sparkle') for (let i = 0; i < 28; i++) {
    const x = r() * W, y = 150 + r() * 1300, ph = r() * 6, s = Math.max(0, Math.sin(T * 3.2 + ph)) * (14 + r() * 26);
    if (s < 3) continue;
    g2.fillStyle = i % 3 ? '#fff8c0' : '#ffffff'; g2.shadowColor = '#ffd23f'; g2.shadowBlur = 24;
    g2.beginPath(); const yy = y - (t * 25 + i) % 40;
    g2.moveTo(x, yy - s); g2.quadraticCurveTo(x, yy, x + s, yy); g2.quadraticCurveTo(x, yy, x, yy + s); g2.quadraticCurveTo(x, yy, x - s, yy); g2.quadraticCurveTo(x, yy, x, yy - s); g2.fill();
    g2.shadowBlur = 0;
  }
  const dv = fx === 'dark_vignette';
  const gr = g2.createRadialGradient(540, 860, dv ? 260 : 700, 540, 860, dv ? 1050 : 1350);
  gr.addColorStop(0, 'rgba(12,4,28,0)'); gr.addColorStop(1, dv ? `rgba(12,4,28,${.9 + .05 * Math.sin(T * 3)})` : 'rgba(30,10,40,.28)');
  g2.fillStyle = gr; g2.fillRect(0, 0, W, H);
}

function caption(T) {
  const ws = timeline.words;
  let i = -1;
  while (i + 1 < ws.length && ws[i + 1].start <= T) i++;
  if (i < 0) return;
  const w = ws[i], next = ws[i + 1];
  const until = next && next.shot === w.shot && next.start - w.end < .35 ? next.start : w.end + .18;
  if (T >= until) return;
  const k = clamp((T - w.start) / .13), pop = k < .65 ? .7 + .45 * (k / .65) : 1.15 - .15 * (k - .65) / .35;
  const text = w.w.toUpperCase();
  let size = 160;
  g2.font = `${size}px cap, capx, sans-serif`;
  const width = g2.measureText(text).width;
  if (width > 860) size *= 860 / width; // 860*1.15 pop still fits in 1080
  g2.save(); g2.translate(540, .68 * H); g2.scale(pop, pop); g2.rotate((i % 2 ? 1 : -1) * .012);
  g2.font = `${size}px cap, capx, sans-serif`; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.lineJoin = 'round';
  g2.strokeStyle = '#1a0c26'; g2.lineWidth = size * .22;
  g2.strokeText(text, 0, size * .07); g2.strokeText(text, 0, 0);
  g2.fillStyle = '#ffffff'; g2.fillText(text, 0, 0);
  g2.restore();
}

function dispose(S) {
  S.scene.traverse(o => { if (o.isMesh && o.material.map) o.material.map.dispose(); if (o.isLight) o.dispose?.(); });
  S.scene.background.dispose?.();
  for (const A of S.actors) A.rig.dispose();
  for (const s of S.shadows) s.rig.dispose();
}

window.init = async (s, tl) => {
  story = s; timeline = tl; current = null;
  await document.fonts.load('100px cap'); await document.fonts.load('100px capx', 'ő');
  if (!document.fonts.check('100px cap')) throw new Error('caption font failed to load');
};
window.frame = (T, type = 'image/jpeg') => {
  let i = timeline.shots.findIndex(s => T < s.end);
  if (i < 0) i = timeline.shots.length - 1;
  const id = timeline.shots[i].id, si = story.shots.findIndex(s => s.id === id);
  if (!current || current.i !== si) { current && dispose(current); current = build(si); }
  update(current, T);
  renderer.render(current.scene, camera);
  g2.drawImage(renderer.domElement, 0, 0, W, H);
  effects(current, T);
  caption(T);
  return out.toDataURL(type, .92);
};
window.ready = true;
