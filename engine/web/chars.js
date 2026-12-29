import { THREE, add, box, cyl, ball, group, mat, shade, canvasTex } from './kit.js';

const INK = '#2a1630';
// ---------- faces ----------
export function drawFace(g, emotion, blink, open, iris) {
  g.clearRect(0, 0, 512, 512);
  g.lineCap = g.lineJoin = 'round';
  const L = 160, R = 352, EY = 262;
  const ell = (x, y, rx, ry, fill, stroke, lw) => {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
  };
  const line = (pts, lw, col = INK) => {
    g.beginPath(); g.moveTo(pts[0], pts[1]);
    if (pts.length === 6) g.quadraticCurveTo(pts[2], pts[3], pts[4], pts[5]); else g.lineTo(pts[2], pts[3]);
    g.strokeStyle = col; g.lineWidth = lw; g.stroke();
  };
  // blush
  const blush = { happy: .75, laughing: .8, crying: .6, smug: .45, shocked: .2, scared: .1 }[emotion] ?? .35;
  ell(100, 345, 52, 30, `rgba(250,90,110,${blush})`); ell(412, 345, 52, 30, `rgba(250,90,110,${blush})`);
  // eyes: [rx, ry, iris radius]
  const shape = { shocked: [66, 82, 24], scared: [62, 76, 22], angry: [58, 58, 34], suspicious: [58, 36, 28], smug: [58, 44, 32], sad: [56, 66, 40], crying: [56, 62, 40] }[emotion] || [56, 70, 38];
  const closed = blink || emotion === 'laughing';
  for (const [x, side] of [[L, 1], [R, -1]]) {
    if (closed) {
      if (emotion === 'laughing') line([x - 50, EY + 14, x, EY - 52, x + 50, EY + 14], 20);
      else line([x - 50, EY, x, EY + 26, x + 50, EY], 18);
      continue;
    }
    const [rx, ry, ir] = shape;
    ell(x, EY, rx, ry, '#fff', INK, 13);
    g.save(); g.beginPath(); g.ellipse(x, EY, rx - 6, ry - 6, 0, 0, 7); g.clip();
    const px = x + side * 6 + (emotion === 'suspicious' ? 22 : emotion === 'smug' ? 14 : 0);
    const py = EY + (emotion === 'sad' || emotion === 'crying' ? 12 : 4);
    ell(px, py, ir, ir * 1.1, iris); ell(px, py, ir * .58, ir * .65, INK);
    ell(px + ir * .35, py - ir * .45, ir * .3, ir * .3, '#fff'); ell(px - ir * .35, py + ir * .4, ir * .14, ir * .14, '#fff');
    if (emotion === 'crying') { g.fillStyle = 'rgba(120,200,255,.75)'; g.fillRect(x - rx, EY + ry * .45, rx * 2, ry); }
    g.restore();
    // lids
    if (emotion === 'suspicious' || emotion === 'smug') line([x - rx - 4, EY - ry * .55, x + rx + 4, EY - ry * .55], 20);
    if (emotion === 'angry') line([x - side * rx, EY - ry - 8, x + side * rx, EY - ry * .4], 20);
  }
  // brows: inner/outer height, per side
  const B = {
    neutral: [0, 0], happy: [-12, -6], sad: [-38, 16], scared: [-48, 0], angry: [42, -20],
    shocked: [-50, -42], smug: [8, -6], crying: [-40, 18], suspicious: [30, 0], laughing: [-22, -10],
  }[emotion];
  for (const [x, side] of [[L, 1], [R, -1]]) {
    const extra = emotion === 'smug' && side < 0 ? -38 : emotion === 'suspicious' && side < 0 ? -52 : 0;
    line([x - side * 62, 158 + B[1] + extra, x, 140 + (B[0] + B[1]) / 2 + extra, x + side * 56, 158 + B[0] + extra], 27, '#3c1f14');
  }
  // mouth
  const mouth = (cx, cy, w, h, kind) => { // filled open mouth
    g.save(); g.beginPath();
    const outline = () => { g.restore(); g.strokeStyle = INK; g.lineWidth = 11; g.stroke(lips); };
    const lips = new Path2D();
    if (kind === 'o') lips.ellipse(cx, cy + h / 2, w / 2, h / 2, 0, 0, 7);
    else if (kind === 'frown') { lips.moveTo(cx - w / 2, cy + h); lips.quadraticCurveTo(cx, cy - h * .7, cx + w / 2, cy + h); lips.quadraticCurveTo(cx, cy + h * .75, cx - w / 2, cy + h); }
    else { lips.moveTo(cx - w / 2, cy); lips.quadraticCurveTo(cx, cy + 10, cx + w / 2, cy); lips.quadraticCurveTo(cx + w * .36, cy + h * 1.35, cx, cy + h * 1.3); lips.quadraticCurveTo(cx - w * .36, cy + h * 1.35, cx - w / 2, cy); }
    lips.closePath(); g.fillStyle = '#6a0f22'; g.fill(lips); g.clip(lips);
    if (kind !== 'frown') { g.fillStyle = '#fff'; g.fillRect(cx - w, cy - 20, w * 2, kind === 'o' ? 32 : 40); }
    ell(cx, cy + h * (kind === 'o' ? .9 : 1.25), w * .28, h * .35, '#f0687c');
    outline();
  };
  const Y = 372;
  switch (emotion) {
    case 'neutral': open ? mouth(256, Y, 92, 56 * open, 'd') : line([218, Y + 14, 256, Y + 32, 294, Y + 14], 14); break;
    case 'happy': mouth(256, Y - 6, open ? 150 : 140, open ? 40 + 42 * open : 52, 'd'); break;
    case 'laughing': mouth(256, Y - 14, 180, open === 0 ? 80 : 60 + 40 * open, 'd'); break;
    case 'sad': open ? mouth(256, Y + 4, 90, 56 * open, 'o') : line([212, Y + 38, 256, Y - 4, 300, Y + 38], 15); break;
    case 'crying': mouth(256, Y, 130, 48 + 30 * open, 'frown'); break;
    case 'scared': mouth(256, Y, 110, 50 + 34 * open, 'frown'); break;
    case 'shocked': mouth(256, Y - 4, 96 + 10 * open, 100 + 24 * open, 'o'); break;
    case 'angry': open ? mouth(256, Y, 130, 30 + 45 * open, 'frown') : (mouth(256, Y, 130, 44, 'frown'), line([204, Y + 30, 308, Y + 30], 7, '#fff')); break;
    case 'smug': open ? mouth(264, Y, 110, 56 * open, 'd') : line([205, Y + 22, 275, Y + 42, 322, Y - 2], 15); break;
    case 'suspicious': open ? mouth(236, Y + 6, 72, 46 * open, 'o') : line([200, Y + 28, 250, Y + 12, 300, Y + 22], 15); break;
  }
  if (emotion === 'crying') for (const x of [118, 394]) {
    g.fillStyle = 'rgba(90,185,255,.9)';
    g.beginPath(); g.moveTo(x - 6, 310); g.quadraticCurveTo(x - 40, 420, x - 14, 500); g.lineTo(x + 22, 500); g.quadraticCurveTo(x, 420, x + 26, 318); g.fill();
  }
  if (emotion === 'scared' || emotion === 'shocked') { // sweat drop
    g.beginPath(); g.moveTo(448, 130); g.quadraticCurveTo(492, 205, 448, 210); g.quadraticCurveTo(404, 205, 448, 130);
    g.fillStyle = '#9fdcff'; g.fill(); g.strokeStyle = INK; g.lineWidth = 7; g.stroke();
  }
}

// ---------- hair ----------
function hair(head, type, col, topC) {
  const h = group(head), dark = shade(col, -.25);
  const b = (w, hh, d, x, y, z, o = {}, c = col) => box(h, w, hh, d, c, x, y, z, { r: .09, ...o });
  // head is 0.9 wide, spans y -.45..+.45, face at z=+.45
  const skull = () => { b(.98, .24, .98, 0, .41, -.01); b(.98, .62, .2, 0, .14, -.42); for (const s of [-1, 1]) { b(.13, .5, .8, s * .435, .26, -.11, { r: .06 }); b(.13, .42, .34, s * .435, -.02, -.34, { r: .06 }); } };
  const fringe = (n, drop, tilt) => { for (let i = 0; i < n; i++) b(.98 / n + .03, drop[i % drop.length], .14, -.49 + (i + .5) * .98 / n, .47 - drop[i % drop.length] / 2, .46, { rz: tilt, r: .05 }, i % 2 ? dark : col); };
  switch (type) {
    case 'short': skull(); b(.66, .2, .14, -.16, .39, .46, { rz: .1, r: .05 }); b(.36, .13, .14, .32, .45, .46, { rz: -.25, r: .05 }, dark); b(.6, .14, .62, -.1, .55, .08, { rz: .1 }); break;
    case 'messy': skull(); fringe(4, [.27, .18, .23, .15], .22);
      for (const [x, z, rz, s] of [[-.32, .15, .6, .25], [0, .25, -.2, .3], [.31, .05, -.65, .27], [-.15, -.25, .3, .28], [.22, -.3, -.4, .24], [-.43, -.15, 1, .2], [.45, .2, -1.1, .19]])
        b(s, s * .8, s, x, .55, z, { rz, rx: z * .5, r: .05 });
      break;
    case 'long': skull(); fringe(2, [.24, .2], .12);
      b(1.06, 1.3, .24, 0, -.2, -.46); [-.39, -.13, .13, .39].forEach((x, i) => b(.26, 1.2 + (i % 2) * .26, .2, x, -.2 - (i % 2) * .13, -.55, { r: .1 }, i % 2 ? col : dark)); b(1.1, .1, .1, 0, .26, -.62, { r: .04 }, '#e8506a'); b(.17, 1.15, .5, -.52, -.14, -.1); b(.17, 1.15, .5, .52, -.14, -.1);
      b(.2, .3, .3, -.52, -.72, .08, { rz: -.25 }); b(.2, .3, .3, .52, -.72, .08, { rz: .25 }); break;
    case 'bun': skull(); fringe(1, [.14], 0); ball(h, .3, col, 0, .78, -.15); add(h, new THREE.TorusGeometry(.19, .055, 8, 20), '#e8506a', 0, .57, -.13, { rx: Math.PI / 2 }); break;
    case 'ponytail': skull(); fringe(3, [.26, .18, .14], -.15);
      ball(h, .2, '#ffd23f', .28, .62, -.4);
      b(.44, .46, .46, .36, .82, -.6, { rz: -.45, r: .2 }); b(.38, .62, .38, .66, .42, -.78, { rz: -.45, r: .18 }); b(.32, .54, .32, .76, -.08, -.74, { rx: -.2, r: .15 }); b(.2, .28, .22, .72, -.44, -.66, { rz: -.35, r: .09 }); break;
    case 'curly': {
      const puff = [];
      for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) puff.push([x * .23, .5 + ((x + z) & 1) * .06 - (Math.abs(x) === 2 && Math.abs(z) === 2) * .1, z * .22 - .02]);
      for (const y of [.3, .08, -.14]) { for (const s of [-1, 1]) for (const z of [-.38, -.14, .1]) puff.push([s * .5, y, z]); for (const x of [-.3, 0, .3]) puff.push([x, y, -.5]); }
      puff.forEach((p, i) => ball(h, .19, i % 3 ? col : dark, ...p));
      for (let x = -2; x <= 2; x++) ball(h, .12, col, x * .2, .42, .44);
      break;
    }
    case 'bald': ball(h, .07, shade('#ffffff', 0), -.2, .44, .22, { s: [1.6, .4, 1] }); b(.08, .12, .4, -.46, .02, -.15); b(.08, .12, .4, .46, .02, -.15); b(.92, .14, .1, 0, -.02, -.45); break;
    case 'cap': b(.94, .5, .14, 0, .12, -.43); b(1.0, .3, 1.0, 0, .45, -.01, { r: .14 }, topC); b(.8, .07, .42, 0, .34, .64, { rx: .12, r: .03 }, shade(topC, -.3)); ball(h, .07, shade(topC, -.3), 0, .62, 0); break;
    case 'beanie': b(.94, .5, .14, 0, .1, -.43); b(1.04, .2, 1.04, 0, .34, 0, { r: .08 }, shade(topC, -.25)); b(.96, .34, .96, 0, .55, -.02, { r: .17 }, topC); ball(h, .18, '#fff4e0', 0, .84, -.02); break;
    case 'hood': b(1.18, .2, 1.1, 0, .55, -.05, {}, topC); b(.34, 1.12, 1.1, -.52, .02, -.05, { r: .17 }, topC); b(.34, 1.12, 1.1, .52, .02, -.05, { r: .17 }, topC); b(1.18, 1.12, .2, 0, .02, -.52, {}, topC); fringe(3, [.2, .14, .12], .1); break;
  }
  return h;
}

// ---------- body ----------
export function makeCharacter(c) {
  const root = group(null), body = group(root, 0, .6, 0); // body pivots at the hips
  const top = c.top_color, bot = c.bottom_color, skin = c.skin, dark = shade(top, -.25), white = '#fbf6ee';
  const torso = group(body);
  box(torso, .7, .72, .42, c.top === 'apron' ? top : top, 0, .36, 0, { r: .09 });
  const head = group(torso, 0, 1.17, 0);
  box(head, .9, .9, .9, skin, 0, 0, 0, { r: .17 });
  const faceCanvas = document.createElement('canvas'); faceCanvas.width = faceCanvas.height = 512;
  const faceTex = new THREE.CanvasTexture(faceCanvas); faceTex.colorSpace = THREE.SRGBColorSpace; faceTex.anisotropy = 4;
  // faces are lit mostly by their own emissive so expressions stay readable at night
  const faceMat = new THREE.MeshLambertMaterial({ map: faceTex, transparent: true, color: '#8c8c8c', emissive: '#ffffff', emissiveMap: faceTex, emissiveIntensity: .45 });
  add(head, new THREE.PlaneGeometry(.82, .82), faceMat, 0, -.03, .453, { cast: false });
  hair(head, c.hair, c.hair_color, top);

  const limb = (x, y, parent) => group(parent, x, y, 0);
  const armL = limb(-.47, .66, torso), armR = limb(.47, .66, torso);
  for (const a of [armL, armR]) {
    const short = c.top === 'tshirt' || c.top === 'apron' || c.top === 'dress';
    box(a, .23, short ? .28 : .52, .26, top, 0, short ? -.08 : -.2, 0);
    if (short) box(a, .2, .28, .22, skin, 0, -.34, 0);
    box(a, .22, .2, .25, skin, 0, -.55, 0);
  }
  const legL = limb(-.18, .02, body), legR = limb(.18, .02, body);
  for (const l of [legL, legR]) {
    box(l, .31, .5, .34, c.top === 'dress' ? skin : bot, 0, -.26, 0);
    box(l, .33, .17, .44, c.top === 'dress' ? bot : shade(bot, -.4), 0, -.53, .04);
  }
  const front = .215;
  switch (c.top) {
    case 'hoodie':
      box(torso, .6, .24, .2, dark, 0, .68, -.26, { r: .09 });
      box(torso, .46, .2, .05, dark, 0, .17, front);
      for (const x of [-.1, .1]) { box(torso, .035, .3, .03, white, x, .53, front + .012, { r: .015 }); ball(torso, .035, white, x, .37, front + .02); }
      break;
    case 'tshirt': box(torso, .26, .08, .04, skin, 0, .7, front - .005); box(torso, .22, .22, .03, white, 0, .4, front, { rz: Math.PI / 4 }); break;
    case 'jacket':
      box(torso, .24, .72, .03, white, 0, .36, front - .002, { r: .01 });
      for (const s of [-1, 1]) box(torso, .1, .34, .04, dark, s * .15, .56, front + .012, { rz: s * -.35 });
      box(torso, .72, .1, .44, dark, 0, .05, 0);
      break;
    case 'dress':
      cyl(body, .42, .66, .52, top, 0, -.13, 0, { n: 10, s: [1, 1, .72] });
      cyl(body, .665, .675, .07, white, 0, -.37, 0, { n: 10, s: [1, 1, .72] });
      box(torso, .72, .09, .44, shade(top, .45), 0, .12, 0); box(torso, .3, .1, .04, white, 0, .68, front);
      break;
    case 'apron': {
      const a = shade(bot, .3);
      box(torso, .46, .42, .04, a, 0, .34, front + .01); box(body, .62, .46, .05, a, 0, -.12, .25);
      for (const x of [-.19, .19]) box(torso, .07, .22, .04, a, x, .64, front);
      box(torso, .72, .08, .45, a, 0, .1, 0); box(body, .26, .18, .03, shade(a, -.25), 0, -.14, .29);
      break;
    }
    case 'uniform':
      for (const y of [.55, .38, .21]) ball(torso, .045, '#ffd23f', 0, y, front);
      box(torso, .15, .17, .04, '#ffd23f', -.2, .54, front, { r: .04 });
      box(torso, .72, .11, .44, '#1c1c24', 0, .08, 0); box(torso, .14, .1, .05, '#ffd23f', 0, .08, front);
      for (const s of [-1, 1]) { box(torso, .2, .07, .3, '#ffd23f', s * .3, .74, 0); box(torso, .18, .14, .04, white, s * .1, .68, front, { rz: s * .5 }); }
      break;
  }
  const hatted = c.hair === 'cap' || c.hair === 'beanie';
  switch (c.accessory) {
    case 'glasses':
      for (const s of [-1, 1]) { add(head, new THREE.TorusGeometry(.14, .024, 8, 24), '#1d1d28', s * .155, -.035, .49); box(head, .03, .03, .45, '#1d1d28', s * .47, -.02, .27); box(head, .18, .025, .025, '#1d1d28', s * .385, -.02, .49); }
      box(head, .06, .025, .025, '#1d1d28', 0, -.01, .49); break;
    case 'bow': { const g = group(head, -.34, hatted ? .66 : .6, .2);
      for (const s of [-1, 1]) box(g, .28, .24, .14, '#ff4f8b', s * .16, 0, 0, { rz: s * .35, r: .07 }); ball(g, .09, '#d92a6b', 0, 0, .03); break; }
    case 'backpack':
      box(torso, .6, .66, .3, '#e8862e', 0, .38, -.38, { r: .12 }); box(torso, .4, .24, .1, '#c96a17', 0, .26, -.56);
      for (const s of [-1, 1]) box(torso, .09, .66, .05, '#c96a17', s * .26, .4, front + .02); break;
    case 'scarf':
      box(torso, .76, .17, .52, '#e23d4f', 0, .72, 0, { r: .08 }); box(torso, .2, .46, .07, '#e23d4f', .17, .48, .27, { rz: .12 }); box(torso, .2, .07, .08, '#fff1d0', .15, .31, .28, { rz: .12 }); break;
    case 'crown': { const g = group(head, 0, hatted ? .8 : .62, 0);
      cyl(g, .33, .3, .16, '#ffcc22', 0, 0, 0, { n: 10 });
      for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; cyl(g, 0, .09, .22, '#ffcc22', Math.sin(a) * .26, .17, Math.cos(a) * .26, { n: 4 }); }
      ball(g, .06, '#e8334f', 0, 0, .33); break; }
    case 'hat': { const g = group(head, 0, hatted ? .72 : .54, -.02); g.rotation.z = -.07;
      cyl(g, .66, .66, .07, '#3a2a4a', 0, 0, 0, { n: 20 }); cyl(g, .37, .42, .46, '#3a2a4a', 0, .25, 0, { n: 20 }); cyl(g, .425, .43, .12, '#e8a02e', 0, .11, 0, { n: 20 }); break; }
  }
  root.scale.setScalar(c.scale);
  let state = '';
  const rig = {
    root, body, torso, head, armL, armR, legL, legR, def: c,
    face(emotion, blink, open) {
      const k = emotion + +blink + open;
      if (k === state) return;
      state = k;
      drawFace(faceCanvas.getContext('2d'), emotion, blink, open, c.accessory === 'glasses' ? '#4a6fb0' : ['#7a3fb0', '#2f7fc0', '#3d8a4a', '#8a5326'][c.id.length % 4]);
      faceTex.needsUpdate = true;
    },
    tint(color) {
      const m = mat(color, {});
      root.traverse(o => { if (o.isMesh) { if (o.material === faceMat) { faceMat.color.set(color); faceMat.emissive.set(color); } else o.material = m; } });
    },
    dispose() { faceTex.dispose(); faceMat.dispose(); },
  };
  return rig;
}

// ---------- poses ----------
const sin = Math.sin, abs = Math.abs, PI = Math.PI;
const smooth = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
// Sets every joint from scratch, so any t can be posed. Returns vertical lift.
export function pose(r, action, t, emotion, ph, onBed) {
  const { body, torso, head, armL, armR, legL, legR } = r;
  for (const j of [body, torso, head, armL, armR, legL, legR]) { j.rotation.set(0, 0, 0); j.scale.set(1, 1, 1); }
  body.position.set(0, .6, 0); head.position.set(0, 1.17, 0);
  const br = sin(t * 2.4 + ph);
  torso.scale.y = 1 + .018 * br;
  head.rotation.z = .035 * sin(t * 1.1 + ph); head.rotation.y = .09 * sin(t * .7 + ph * 2);
  armL.rotation.z = -.09 - .03 * br; armR.rotation.z = .09 + .03 * br;
  // emotion body language
  if (emotion === 'sad' || emotion === 'crying') { head.rotation.x = .16; torso.rotation.x = .06; if (emotion === 'crying') { head.position.y += .02 * sin(t * 11); torso.scale.y += .02 * sin(t * 11); } }
  if (emotion === 'laughing') { torso.scale.y += .04 * sin(t * 14); head.rotation.x = -.1 + .05 * sin(t * 14); }
  if (emotion === 'scared') body.position.x = .014 * sin(t * 37);
  if (emotion === 'angry') { head.rotation.x = .09; armL.rotation.z = -.28; armR.rotation.z = .28; }
  if (emotion === 'smug') head.rotation.x = -.09;
  if (emotion === 'suspicious') head.rotation.z = .12;
  let lift = 0;
  switch (action) {
    case 'walk': case 'run': {
      const run = action === 'run', w = t * (run ? 13 : 7) + ph, a = run ? 1 : .55;
      legL.rotation.x = a * sin(w); legR.rotation.x = -a * sin(w);
      armL.rotation.x = -a * sin(w) * 1.1; armR.rotation.x = a * sin(w) * 1.1;
      lift = abs(Math.cos(w)) * (run ? .2 : .07); if (run) torso.rotation.x = .25;
      break;
    }
    case 'jump': {
      const p = (t * 1.25 + ph / 7) % 1, air = p > .25;
      const q = air ? sin((p - .25) / .75 * PI) : 0, squash = air ? 0 : sin(p / .25 * PI);
      lift = q * .85; body.scale.set(1 + .14 * squash - .05 * q, 1 - .2 * squash + .08 * q, 1 + .14 * squash - .05 * q);
      armL.rotation.z = -.2 - 2.1 * q; armR.rotation.z = .2 + 2.1 * q; legL.rotation.x = -.5 * q; legR.rotation.x = .3 * q;
      break;
    }
    case 'point': armR.rotation.x = -1.5 + .05 * sin(t * 5); armR.rotation.z = .25; torso.rotation.x = .07; armR.scale.y = 1.1; break;
    case 'wave': armR.rotation.z = 2.55 + .42 * sin(t * 9); armR.rotation.x = -.15; head.rotation.z = -.08; break;
    case 'sit': body.position.y = .62; legL.rotation.x = legR.rotation.x = -1.5; legL.rotation.z = -.06; legR.rotation.z = .06; armL.rotation.x = armR.rotation.x = -.55; break;
    case 'lie_down': armL.rotation.z = -.2; armR.rotation.z = .2; legL.rotation.z = -.07; legR.rotation.z = .07; break;
    case 'hold': armL.rotation.x = armR.rotation.x = -1.15 + .04 * br; armL.rotation.z = .22; armR.rotation.z = -.22; break;
    case 'cheer': {
      const h = abs(sin(t * 6 + ph));
      lift = h * .25; armL.rotation.z = -2.6 - .2 * sin(t * 12); armR.rotation.z = 2.6 + .2 * sin(t * 12); body.scale.y = .95 + .08 * h;
      break;
    }
    case 'cower':
      body.position.y = .5; body.scale.set(1.04, .88, 1.04); torso.rotation.x = .28; head.rotation.x = .08;
      armL.rotation.set(-2.3, 0, .35); armR.rotation.set(-2.3, 0, -.35); armL.position.z = armR.position.z = .12;
      legL.rotation.z = -.14; legR.rotation.z = .14; body.position.x = .02 * sin(t * 33);
      break;
    case 'fall': {
      const k = smooth((t - .25) / .7);
      armL.rotation.z = -2 * k - .3 * sin(t * 15) * (1 - k); armR.rotation.z = 2 * k + .3 * sin(t * 15) * (1 - k);
      legL.rotation.x = -.5 * sin(k * PI); legR.rotation.x = .35 * sin(k * PI);
      break;
    }
  }
  if (action !== 'cower') armL.position.z = armR.position.z = 0;
  return lift;
}
