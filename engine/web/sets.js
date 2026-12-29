import { THREE, add, box, cyl, ball, group, shade, glow, mat, canvasTex, rng } from './kit.js';

// Stage (|x|<2.3, -2<z<2) is kept clear. Indoor back wall is at z=WALL.
export const WALL = -3.2;
const INDOOR = new Set(['kitchen', 'bedroom', 'living_room', 'classroom', 'school_hall', 'shop', 'basement']);
export const isIndoor = s => INDOOR.has(s);

const floorTex = (kind, a, b) => canvasTex(256, 256, (g) => {
  const r = rng(kind + a);
  g.fillStyle = a; g.fillRect(0, 0, 256, 256);
  if (kind === 'tile') { g.fillStyle = b; g.fillRect(0, 0, 128, 128); g.fillRect(128, 128, 128, 128); }
  if (kind === 'plank') for (let i = 0; i < 8; i++) { g.fillStyle = shade(a, (r() - .5) * .25); g.fillRect(i * 32, 0, 32, 256); g.fillStyle = b; g.fillRect(i * 32, 0, 2, 256); g.fillRect(i * 32, r() * 256, 32, 3); }
  if (kind === 'speckle') for (let i = 0; i < 420; i++) { g.fillStyle = i % 2 ? b : shade(a, .12); g.fillRect(r() * 256, r() * 256, 3 + r() * 5, 3 + r() * 5); }
}, [20, 20]);

function ground(s, kind, a, b) {
  const m = add(s, new THREE.PlaneGeometry(60, 60), new THREE.MeshLambertMaterial({ map: floorTex(kind, a, b) }), 0, 0, 0, { rx: -Math.PI / 2, cast: false });
  m.userData.floor = true;
}
function room(s, wall, trim, kind, a, b) {
  ground(s, kind, a, b);
  box(s, 24, 16, .2, wall, 0, 8, WALL - .1, { r: 0, cast: false });
  for (const x of [-6, 6]) box(s, .2, 16, 16, shade(wall, -.1), x, 8, WALL + 8, { r: 0, cast: false });
  box(s, 12, .26, .08, trim, 0, .13, WALL + .04);
  box(s, 12, .12, .1, trim, 0, 4.3, WALL + .05);
  for (let x = -5.6; x < 6; x += .8) box(s, .3, 11, .02, shade(wall, .12), x, 9.9, WALL + .01, { r: 0, cast: false }); // upper stripes
}
const skyColors = { day: ['#6fc3ff', '#d6f2ff'], sunset: ['#7a5bc0', '#ffb070'], night: ['#0d1440', '#34407e'] };
export const SKY = skyColors;

function windowAt(s, time, x, y, w = 1.3, h = 1.5) {
  const tex = canvasTex(128, 160, g => {
    const gr = g.createLinearGradient(0, 0, 0, 160); gr.addColorStop(0, skyColors[time][0]); gr.addColorStop(1, skyColors[time][1]);
    g.fillStyle = gr; g.fillRect(0, 0, 128, 160);
    if (time === 'night') { g.fillStyle = '#fff6c8'; g.beginPath(); g.arc(88, 40, 16, 0, 7); g.fill(); for (let i = 0; i < 22; i++) g.fillRect((i * 47) % 126, (i * 31) % 120, 2, 2); }
    else { g.fillStyle = time === 'day' ? '#fff' : '#ffd9b0'; for (const [cx, cy] of [[34, 48], [52, 40], [68, 50], [96, 92], [112, 96]]) { g.beginPath(); g.arc(cx, cy, 15, 0, 7); g.fill(); } }
    g.fillStyle = time === 'night' ? '#141a3a' : '#5fae58'; g.beginPath(); g.ellipse(40, 170, 90, 40, 0, 0, 7); g.fill();
  });
  add(s, new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex }), x, y, WALL + .03, { cast: false });
  const f = '#fdf6e8';
  for (const dy of [-h / 2, h / 2]) box(s, w + .2, .1, .14, f, x, y + dy, WALL + .07);
  for (const dx of [-w / 2, 0, w / 2]) box(s, .09, h, .12, f, x + dx, y, WALL + .07);
  box(s, w + .4, .08, .3, f, x, y - h / 2 - .08, WALL + .15);
}
function curtains(s, x, y, c, w = 1.3, h = 1.5) {
  for (const d of [-1, 1]) for (let i = 0; i < 2; i++) cyl(s, .11, .15, h + .5, shade(c, i * .12), x + d * (w / 2 + .16 + i * .17), y - .1, WALL + .2, { n: 8 });
  box(s, w + 1, .1, .1, '#7a5232', x, y + h / 2 + .2, WALL + .2);
}
function picture(s, x, y, w, h, frame, seed) {
  const r = rng('pic' + seed);
  const tex = canvasTex(128, 128, g => {
    const hue = r() * 360;
    g.fillStyle = `hsl(${hue},70%,82%)`; g.fillRect(0, 0, 128, 128);
    g.fillStyle = `hsl(${hue + 150},65%,55%)`; g.beginPath(); g.arc(30 + r() * 60, 40 + r() * 20, 20, 0, 7); g.fill();
    g.fillStyle = `hsl(${hue + 220},50%,45%)`; g.beginPath(); g.moveTo(0, 128); g.lineTo(50, 60 + r() * 20); g.lineTo(100, 128); g.fill();
    g.fillStyle = `hsl(${hue + 90},45%,42%)`; g.beginPath(); g.moveTo(45, 128); g.lineTo(95, 75); g.lineTo(140, 128); g.fill();
  });
  box(s, w + .12, h + .12, .06, frame, x, y, WALL + .04);
  add(s, new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: tex }), x, y, WALL + .075, { cast: false });
}
function shelf(s, x, y, w, seed, z = WALL + .2) {
  const r = rng('shelf' + seed), cols = ['#e8554e', '#4a90d9', '#f2b83c', '#57b36a', '#9a68d0', '#f08a3c'];
  box(s, w, .08, .36, '#9a6b42', x, y, z);
  for (let px = x - w / 2 + .1; px < x + w / 2 - .12;) {
    const kind = r(), c = cols[r() * 6 | 0];
    if (kind < .65) { const bw = .08 + r() * .08, bh = .3 + r() * .25; box(s, bw, bh, .24, c, px + bw / 2, y + .04 + bh / 2, z, { r: .012 }); px += bw + .015; }
    else if (kind < .82) { cyl(s, .11, .09, .24, c, px + .12, y + .16, z); ball(s, .14, '#4f9e52', px + .12, y + .38, z); px += .32; }
    else { cyl(s, .1, .1, .3, c, px + .11, y + .19, z); cyl(s, .11, .11, .06, '#e8e2d0', px + .11, y + .37, z); px += .28; }
  }
}
function plant(s, x, z, k = 1) {
  cyl(s, .22 * k, .16 * k, .4 * k, '#c8683c', x, .2 * k, z);
  for (const [dx, dy, dz, r] of [[0, .75, 0, .32], [-.22, .58, .05, .22], [.22, .62, -.05, .24], [.05, 1.05, 0, .2]])
    ball(s, r * k, shade('#3f9c4c', dy - .7), x + dx * k, dy * k, z + dz * k, { s: [1, 1.15, 1] });
}
function rug(s, c, x = 0, z = -.2, rx = 2.2, rz = 1.5) {
  cyl(s, 1, 1, .02, c, x, .012, z, { n: 40, s: [rx, 1, rz], cast: false });
  cyl(s, 1, 1, .022, shade(c, .35), x, .013, z, { n: 40, s: [rx * .76, 1, rz * .76], cast: false });
  cyl(s, 1, 1, .024, c, x, .014, z, { n: 40, s: [rx * .66, 1, rz * .66], cast: false });
}
function cabinet(s, x, w, h, c, z = WALL + .35, doors = 2) {
  box(s, w, h, .65, c, x, h / 2, z);
  for (let i = 0; i < doors; i++) { const dw = w / doors, px = x - w / 2 + dw * (i + .5); box(s, dw - .1, h - .2, .04, shade(c, .15), px, h / 2, z + .33); ball(s, .04, '#ffd25a', px + dw * (i % 2 ? -.3 : .3), h * .6, z + .38); }
}
function bunting(s, y, z) {
  const cols = ['#ff5c6c', '#ffd23f', '#4ac0ff', '#6ed06a', '#b073f0'];
  for (let i = -11; i <= 11; i++) { const yy = y + .02 * i * i * .25; cyl(s, .16, 0, .28, cols[(i + 15) % 5], i * .34, yy - .16, z, { n: 3, s: [1, 1, .2] }); box(s, .36, .025, .02, '#5a4a40', i * .34, yy, z, { rz: i * .03, r: 0 }); }
}
function hangingLamp(s, x, y, z, c) {
  cyl(s, .015, .015, 5, '#4a3b30', x, y + 2.7, z, { n: 5, cast: false });
  cyl(s, .14, .4, .3, c, x, y, z, { cast: false }); ball(s, .14, glow('#fff0b8'), x, y - .15, z, { cast: false });
}

// ----- outdoors -----
function tree(s, x, z, h, c, pine) {
  cyl(s, .16, .24, h * .45, '#6e4a2e', x, h * .22, z, { n: 7 });
  if (pine) for (let i = 0; i < 3; i++) cyl(s, 0, h * (.34 - i * .07), h * .36, shade(c, i * .1), x, h * (.48 + i * .2), z, { n: 8 });
  else for (const [dx, dy, r] of [[0, .72, .3], [-.18, .56, .21], [.19, .6, .22], [.02, .93, .18]]) ball(s, r * h, shade(c, dy - .7), x + dx * h, dy * h, z);
}
function bush(s, x, z, k, c = '#4f9e48') { for (const [dx, r] of [[0, .42], [-.38, .28], [.4, .32]]) ball(s, r * k, shade(c, dx * .2), x + dx * k, r * k * .75, z); }
function flowers(s, r, n, x0, x1, z0, z1) {
  const cols = ['#ff6b8a', '#ffd23f', '#ffffff', '#b980ff'];
  for (let i = 0; i < n; i++) { const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0); cyl(s, .015, .015, .16, '#3d8a3a', x, .08, z, { n: 4, cast: false }); ball(s, .065, cols[i % 4], x, .18, z, { s: [1, .7, 1], cast: false }); }
}
function house(s, x, z, w, h, wall, roof, lit) {
  box(s, w, h, 1.2, wall, x, h / 2, z);
  cyl(s, 0, w * .76, h * .42, roof, x, h + h * .21, z, { n: 4, ry: Math.PI / 4, s: [1, 1, .9] });
  box(s, .5, .9, .06, shade(roof, -.2), x - w * .2, .45, z + .62);
  const win = lit ? glow('#ffd36a') : '#bfe6ff';
  for (const [dx, dy] of [[w * .22, .75], [-w * .22, h * .72], [w * .22, h * .72]]) { box(s, .55, .55, .05, '#fdf6e8', x + dx, dy, z + .61); box(s, .43, .43, .06, win, x + dx, dy, z + .62); box(s, .04, .45, .08, '#fdf6e8', x + dx, dy, z + .62, { r: 0 }); box(s, .45, .04, .08, '#fdf6e8', x + dx, dy, z + .62, { r: 0 }); }
}
function streetLamp(s, x, z, lit) {
  cyl(s, .07, .1, 3, '#3c3c4c', x, 1.5, z); box(s, .34, .36, .34, lit ? glow('#ffe08a') : '#e8f0f8', x, 3.15, z); cyl(s, 0, .3, .2, '#3c3c4c', x, 3.45, z, { n: 4, ry: Math.PI / 4 });
}
function fence(s, z, c, x0 = -8, x1 = 8) {
  for (let x = x0; x <= x1; x += .36) { box(s, .18, .8, .07, c, x, .4, z, { r: .03 }); }
  for (const y of [.25, .6]) box(s, x1 - x0, .08, .05, shade(c, -.1), (x0 + x1) / 2, y, z - .05, { r: 0 });
}
function hills(s, c, z, r) { for (const [x, k] of [[-9, 1], [-2, .7], [6, 1.2], [13, .8]]) ball(s, r * k, shade(c, k * .1), x, -r * k * .45, z, { cast: false }); }

const S = {
  kitchen(s, time) {
    room(s, '#ffd9a0', '#fff4e0', 'tile', '#f4ece0', '#8fc9c4');
    windowAt(s, time, .35, 2.55, 1.3, 1.2); curtains(s, .35, 2.55, '#e8604c', 1.3, 1.2);
    cabinet(s, .2, 2.9, .95, '#5fb3a8', WALL + .35, 4); box(s, 3, .12, .75, '#f6f0e6', .2, 1.0, WALL + .37);
    box(s, .75, .05, .5, '#3a3a44', 1.15, 1.08, WALL + .35); cyl(s, .18, .18, .24, '#e8554e', 1.1, 1.22, WALL + .35); cyl(s, .05, .05, .08, '#333', 1.1, 1.38, WALL + .35);
    cyl(s, .2, .14, .16, '#f2b83c', -.55, 1.14, WALL + .4); for (const [x, c] of [[-.62, '#e8443c'], [-.48, '#ffb02e'], [-.55, '#7ac943']]) ball(s, .09, c, x, 1.27, WALL + .4);
    box(s, 1.05, 2.5, .8, '#eef4f8', -2.05, 1.25, WALL + .45, { r: .12 }); box(s, 1.07, .04, .82, '#a8b8c4', -2.05, 1.6, WALL + .45); box(s, .07, .5, .07, '#8a9aa8', -1.65, 2.0, WALL + .9); box(s, .07, .7, .07, '#8a9aa8', -1.65, 1.1, WALL + .9);
    for (const [x, y, c] of [[-2.3, 2.1, '#ff5c6c'], [-2.05, 1.9, '#4ac0ff'], [-2.25, 1.2, '#ffd23f']]) box(s, .2, .25, .02, c, x, y, WALL + .87);
    cabinet(s, 2.25, 1.0, .95, '#5fb3a8'); box(s, 1.05, .12, .75, '#f6f0e6', 2.25, 1.0, WALL + .37); box(s, .55, .4, .4, '#d8d8e4', 2.25, 1.27, WALL + .35);
    shelf(s, -1.1, 3.7, 1.7, 'k1'); shelf(s, 1.7, 3.55, 1.5, 'k2'); shelf(s, 1.9, 2.55, 1.1, 'k3');
    bunting(s, 4.75, WALL + .12); hangingLamp(s, -.55, 4.0, -1.8, '#e8604c'); rug(s, '#e8804c');
  },
  bedroom(s, time) {
    room(s, '#a9b8ee', '#f4ecff', 'plank', '#c98d5a', '#8a5a36');
    windowAt(s, time, -.1, 2.55, 1.35, 1.45); curtains(s, -.1, 2.55, '#b05cc0', 1.35, 1.45);
    const bed = group(s, 1.75, 0, WALL + .75); box(bed, 2.1, .4, 1.3, '#8a5a36', 0, .3, 0); box(bed, 2.0, .28, 1.2, '#fbf6ee', 0, .62, 0, { r: .12 }); box(bed, 1.35, .2, 1.26, '#4aa0d8', -.35, .74, 0, { r: .09 }); box(bed, .5, .24, .85, '#fff', .65, .84, 0, { r: .11 }); box(bed, .18, 1.4, 1.35, '#6f4426', 1.06, .7, 0);
    cabinet(s, -2.3, 1.2, 1.25, '#e89a5c'); box(s, 1.25, .1, .7, '#b56e38', -2.3, 1.3, WALL + .35);
    cyl(s, .05, .08, .4, '#4a3b55', -2.45, 1.55, WALL + .4); cyl(s, .17, .3, .3, glow('#ffd98a'), -2.45, 1.88, WALL + .4, { cast: false });
    box(s, .24, .3, .06, '#ff5c6c', -1.98, 1.5, WALL + .45, { ry: .2 });
    shelf(s, -1.75, 3.45, 1.5, 'b1'); shelf(s, 1.55, 3.3, 1.7, 'b2'); picture(s, 1.75, 2.25, .9, .7, '#fdf6e8', 'b'); picture(s, -1.75, 2.45, .65, .8, '#ffd23f', 'b3');
    for (let i = -8; i <= 8; i++) ball(s, .06, glow(['#ffd23f', '#ff8ab0', '#8ae0ff'][(i + 9) % 3]), i * .34, 4.05 - .16 * Math.abs(Math.sin(i * .8)), WALL + .12, { cast: false });
    rug(s, '#8a5cd0'); box(s, .34, .34, .34, '#e8554e', -1.75, .17, -2.15, { ry: .4 }); ball(s, .2, '#ffd23f', 2.5, .2, -1.6); plant(s, -3.1, -2.3, 1.1);
  },
  living_room(s, time) {
    room(s, '#f2b9a0', '#fff0e0', 'plank', '#d09a62', '#96663c');
    windowAt(s, time, -1.35, 2.75, 1.2, 1.4); curtains(s, -1.35, 2.75, '#3fa08a', 1.2, 1.4);
    const so = group(s, .25, 0, WALL + .65); const c = '#4a7fc8';
    box(so, 2.7, .42, .95, shade(c, -.15), 0, .35, 0, { r: .12 }); box(so, 2.7, .85, .3, c, 0, .9, -.34, { r: .14 });
    for (const x of [-.66, .66]) box(so, 1.28, .22, .72, c, x, .66, .07, { r: .1 });
    for (const x of [-1.45, 1.45]) box(so, .34, .72, 1.0, c, x, .55, 0, { r: .15 });
    box(so, .5, .45, .18, '#ffd23f', -.85, .98, -.08, { rz: .2, r: .09 }); box(so, .5, .45, .18, '#ff6b8a', .9, .98, -.08, { rz: -.25, r: .09 });
    cabinet(s, -2.45, .95, .8, '#b5733f'); plant(s, -2.45, WALL + .35, .1); ball(s, .2, '#57b36a', -2.6, 1.0, WALL + .4);
    plant(s, 2.45, WALL + .6, 1.35);
    picture(s, .55, 2.6, 1.2, .9, '#7a5232', 'l1'); picture(s, 1.85, 2.75, .6, .75, '#fdf6e8', 'l2'); picture(s, .2, 3.75, .7, .55, '#fdf6e8', 'l3');
    shelf(s, 1.7, 3.7, 1.4, 'l'); shelf(s, -.9, 4.0, 1.2, 'l5'); hangingLamp(s, -.6, 4.4, -2, '#ffd23f'); bunting(s, 5.1, WALL + .12);
    rug(s, '#d0505c', 0, -.1, 2.3, 1.6);
  },
  classroom(s, time) {
    room(s, '#cfe8b8', '#a8774a', 'plank', '#d8ab72', '#9a7046');
    box(s, 3.35, 1.75, .08, '#9a6b42', -.1, 2.15, WALL + .05); box(s, 3.15, 1.55, .04, '#2f6b52', -.1, 2.15, WALL + .1);
    const chalk = canvasTex(512, 256, g => { g.strokeStyle = g.fillStyle = '#eafff2'; g.lineWidth = 6; g.font = '64px sans-serif'; g.fillText('2 + 2 = ?', 40, 80); g.fillText('A B C', 310, 200); g.beginPath(); g.arc(400, 80, 45, 0, 7); g.stroke(); g.beginPath(); g.moveTo(50, 220); g.lineTo(130, 120); g.lineTo(210, 220); g.closePath(); g.stroke(); });
    add(s, new THREE.PlaneGeometry(3, 1.5), new THREE.MeshBasicMaterial({ map: chalk, transparent: true, opacity: .85 }), -.1, 2.15, WALL + .125, { cast: false });
    box(s, 3.2, .08, .18, '#9a6b42', -.1, 1.25, WALL + .14); box(s, .2, .05, .08, '#fff', -.6, 1.32, WALL + .16);
    windowAt(s, time, -2.75, 2.4, 1.0, 1.6);
    for (const [x, z] of [[-2.35, -2.25], [2.3, -2.25]]) { box(s, .95, .09, .65, '#e0a860', x, .85, z); for (const d of [-.38, .38]) box(s, .07, .82, .5, '#8a94a8', x + d, .41, z); box(s, .3, .08, .24, '#e8554e', x - .15, .94, z); }
    cyl(s, .22, .22, .05, '#fdfdf4', 2.35, 3.0, WALL + .08, { rx: Math.PI / 2 }); add(s, new THREE.TorusGeometry(.23, .035, 8, 24), '#c23b3b', 2.35, 3.0, WALL + .1); box(s, .025, .16, .01, '#222', 2.35, 3.07, WALL + .12); box(s, .12, .025, .01, '#222', 2.4, 3.0, WALL + .12);
    for (let i = 0; i < 5; i++) picture(s, -1.6 + i * .8, 3.75 + (i % 2) * .1, .55, .65, ['#ff5c6c', '#ffd23f', '#4ac0ff', '#6ed06a', '#b073f0'][i], 'c' + i);
    shelf(s, 2.3, 1.9, 1.0, 'c'); ball(s, .25, '#3f8fd8', 2.25, 1.2, -2.3); bunting(s, 4.85, WALL + .12);
  },
  school_hall(s, time) {
    room(s, '#f3dca8', '#3f78b0', 'tile', '#e8e4da', '#9fb4c8');
    box(s, 12, 1.3, .04, '#6fa8d8', 0, .65, WALL + .02, { r: 0 });
    const cols = ['#e8554e', '#4a90d9', '#f2b83c', '#57b36a'];
    for (let i = -5; i <= 5; i++) { if (i === 0) continue; const x = i * .56 + (i > 0 ? .42 : -.42), c = cols[(i + 8) % 4]; box(s, .52, 2.2, .45, c, x, 1.1, WALL + .25); for (let k = 0; k < 3; k++) box(s, .3, .035, .02, shade(c, -.35), x, 1.9 - k * .09, WALL + .49, { r: 0 }); ball(s, .035, '#eee', x + .16, 1.15, WALL + .5); box(s, .26, .1, .02, '#fff', x, 1.6, WALL + .48); }
    box(s, 1.2, 2.55, .1, '#a8774a', 0, 1.27, WALL + .06); for (const x of [-.28, .28]) { box(s, .42, .6, .04, '#bfe6ff', x, 1.85, WALL + .12); ball(s, .05, '#ffd25a', x * .25, 1.15, WALL + .13); } box(s, .03, 2.5, .02, '#6f4426', 0, 1.27, WALL + .12, { r: 0 });
    box(s, 1.0, .3, .06, '#2f9e5a', 0, 2.85, WALL + .08); box(s, .5, .07, .02, '#fff', 0, 2.85, WALL + .12);
    for (let i = 0; i < 4; i++) picture(s, -1.9 + i * 1.27, 3.55, .8, .6, '#a8774a', 'h' + i);
    bunting(s, 4.8, WALL + .15); for (const x of [-1.6, 1.6]) hangingLamp(s, x, 4.5, -1.8, '#eef4f8');
    box(s, 1.3, .12, .45, '#c98d5a', -3.0, .5, -1.6, { ry: Math.PI / 2 }); box(s, .1, .45, .4, '#666', -3.0, .22, -2.1); box(s, .1, .45, .4, '#666', -3.0, .22, -1.1); plant(s, 2.9, -2.0, 1.2);
  },
  street(s, time) {
    const lit = time !== 'day';
    ground(s, 'speckle', '#b9b4ac', '#a39e96');
    box(s, 60, .02, 3.2, '#55555f', 0, .005, -4.6, { r: 0, cast: false }); for (let x = -9; x < 10; x += 1.4) box(s, .7, .02, .1, '#ffe070', x, .02, -4.6, { r: 0, cast: false });
    for (const z of [-2.95, -6.25]) box(s, 60, .14, .22, '#d8d4cc', 0, .07, z);
    house(s, -3.3, -8, 2.4, 2.6, '#f2a65a', '#b0413e', lit); house(s, -.6, -8.3, 2.5, 3.4, '#7fc4c0', '#4a5a9a', lit); house(s, 2.25, -8, 2.4, 2.3, '#f27d8c', '#7a4a3a', lit); house(s, 5.1, -8.2, 2.5, 3.0, '#f5d76e', '#5a7a4a', lit);
    house(s, -6.2, -8.2, 2.5, 3.0, '#b9a0e0', '#8a3a5a', lit);
    streetLamp(s, -2.2, -2.7, lit); streetLamp(s, 2.6, -6.6, lit);
    tree(s, 2.55, -2.6, 2.3, '#57a84c'); bush(s, -3.0, -2.4, 1); bush(s, 3.4, -1.6, .8);
    for (const x of [-10, -7, 8, 11]) tree(s, x, -10, 4, '#4f9e48'); hills(s, '#78b86a', -18, 6);
    box(s, .3, .55, .3, '#d8443c', -2.55, .28, -1.5, { r: .1 }); ball(s, .17, '#d8443c', -2.55, .6, -1.5);
  },
  park(s, time) {
    const r = rng('park');
    ground(s, 'speckle', '#7cc456', '#66ae45');
    box(s, 3.2, .02, 24, '#e6cf9a', 0, .002, 0, { r: 0, cast: false }); for (const x of [-1.68, 1.68]) box(s, .16, .07, 24, '#cdb07c', x, .03, 0, { cast: false });
    fence(s, -4.6, '#fdf6e8');
    tree(s, -2.7, -3.4, 3.6, '#4f9e48'); tree(s, 2.9, -3.8, 4.0, '#64ac40'); tree(s, -5.5, -7, 4.5, '#3f8a48'); tree(s, .9, -8.5, 4.6, '#54a04c'); tree(s, 5.8, -7, 3.8, '#6fb44a');
    const b = group(s, -.35, 0, -3.3); for (const y of [.5, .9, 1.15]) box(b, 1.7, .16, y > .6 ? .09 : .55, '#c9763c', 0, y, y > .6 ? -.3 : 0); for (const x of [-.7, .7]) box(b, .1, .5, .5, '#44444f', x, .25, 0);
    bush(s, 1.85, -3.0, 1); bush(s, -1.9, -2.7, .7); bush(s, 3.6, -1.5, .9); bush(s, -3.6, -1.2, 1.1);
    flowers(s, r, 45, -3.5, -1.9, -2.6, 1.5); flowers(s, r, 45, 1.9, 3.5, -2.6, 1.5); flowers(s, r, 40, -4, 4, -4.4, -2.6);
    hills(s, '#8ac870', -16, 6);
    cyl(s, .05, .05, 1.6, '#3c3c4c', 2.2, .8, -2.7); ball(s, .2, time === 'day' ? '#fff' : glow('#ffe08a'), 2.2, 1.7, -2.7);
  },
  shop(s, time) {
    room(s, '#bfe6d8', '#e8604c', 'tile', '#f6e8d0', '#e0b080');
    for (const y of [1.55, 2.35, 3.15]) { shelf(s, -1.55, y, 2.0, 's' + y); shelf(s, 1.55, y, 2.0, 't' + y); }
    cabinet(s, -1.9, 1.5, .9, '#f2a65a'); cabinet(s, 1.9, 1.5, .9, '#f2a65a');
    box(s, 1.55, .1, .75, '#fdf6e8', -1.9, .95, WALL + .37); box(s, 1.55, .1, .75, '#fdf6e8', 1.9, .95, WALL + .37);
    for (let i = 0; i < 4; i++) { cyl(s, .17, .12, .18, '#e8a860', -2.45 + i * .37, 1.09, WALL + .45); ball(s, .13, ['#c8803c', '#e8a0b0', '#8a5030', '#f2d080'][i], -2.45 + i * .37, 1.22, WALL + .45); }
    box(s, .65, .4, .45, '#e8554e', 1.9, 1.2, WALL + .4); box(s, .4, .22, .06, glow('#bfffd0'), 1.9, 1.5, WALL + .5);
    // awning
    for (let i = -8; i <= 8; i++) box(s, .36, .1, .8, i % 2 ? '#fff6ea' : '#e8604c', i * .36, 4.0, WALL + .35, { rx: .45 });
    box(s, 2.3, .65, .08, '#7a4a8a', 0, 4.75, WALL + .06); for (const x of [-.6, 0, .6]) ball(s, .18, ['#ffd23f', '#ff8ab0', '#8ae0ff'][x / .6 + 1], x, 4.75, WALL + .12, { s: [1, 1, .35] });
    for (const [x, c] of [[-2.75, '#d8a860'], [2.8, '#c8904c']]) { box(s, .7, .55, .6, c, x, .28, -1.9, { ry: .3 }); box(s, .5, .4, .45, shade(c, .15), x, .76, -1.9, { ry: -.2 }); }
    for (const x of [-.45, .45]) hangingLamp(s, x * 2.4, 3.9, -1.4, '#57b36a'); picture(s, 0, 2.4, .7, .9, '#7a5232', 'shop');
  },
  forest(s, time) {
    const r = rng('forest');
    ground(s, 'speckle', '#4e8c46', '#3c7238');
    for (let z = -12; z < 12; z += .7) cyl(s, 1, 1, .02, '#8a7048', Math.sin(z * .6) * .25, .002 + (z % 1.4 ? .001 : 0), z, { n: 14, s: [1.5, 1, .75], cast: false });
    for (let i = 0; i < 34; i++) { // two bands of pines, leaving a path in the middle
      const side = i % 2 ? 1 : -1, x = side * (1.9 + r() * 6), z = -3 - r() * 9;
      tree(s, x, z, 3 + r() * 2.5, ['#2f7a4a', '#3f8a3c', '#266a52'][i % 3], true);
    }
    for (let i = 0; i < 9; i++) tree(s, -7 + i * 1.8 + r(), -13 - r() * 2, 5 + r() * 2, '#235c48', true);
    for (let i = 0; i < 14; i++) { const x = (i % 2 ? 1 : -1) * (2.1 + r() * 1.6), z = -2.8 + r() * 4; i % 3 ? bush(s, x, z, .3 + r() * .5, '#3f8a40') : (cyl(s, .06, .08, .2, '#f4ead8', x, .1, z), ball(s, .17, '#e8443c', x, .22, z, { s: [1, .65, 1] })); }
    for (const [x, z, k] of [[-2.4, -2.2, .4], [2.6, -2.6, .55]]) box(s, k * 1.4, k, k, '#8d8a92', x, k * .4, z, { r: k * .35, ry: .5 });
    flowers(s, r, 30, -3, 3, -4, -2);
    for (let i = 0; i < 16; i++) ball(s, .025, glow('#e8ff7a'), -2.5 + r() * 5, .6 + r() * 2.8, -2.2 - r() * 2, { cast: false }).userData.fly = time !== 'day' ? i + 1 : 0;
  },
  rooftop(s, time) {
    const r = rng('roof'), lit = time !== 'day';
    ground(s, 'tile', '#9c97a8', '#8d889a');
    box(s, 14, .7, .35, '#c8685a', 0, .35, -3.4); box(s, 14, .14, .5, '#e8d8c8', 0, .76, -3.4);
    for (let i = 0; i < 22; i++) { // skyline
      const far = i > 10, x = -11 + (i % 11) * 2.15 + r(), w = 1.3 + r() * .8, h = 1 + r() * (far ? 6.5 : 3.6), z = far ? -20 : -11;
      const c = ['#7a86c0', '#b0708a', '#5a9aa8', '#c89060', '#8a70b0'][i % 5];
      box(s, w, h + 6, 1, shade(c, far ? .25 : 0), x, h / 2 - 3, z, { cast: false });
      for (let y = .3; y < h - .2; y += .55) for (let k = -1; k <= 1; k++) if (r() < .7) box(s, .22, .28, .04, lit ? glow(r() < .7 ? '#ffd870' : '#8a6a40') : '#cfeaff', x + k * w * .28, y, z + .52, { r: 0, cast: false });
    }
    const t = group(s, -2.35, 0, -2.6); for (const x of [-.4, .4]) for (const z of [-.3, .3]) box(t, .1, 1.3, .1, '#555', x, .65, z); cyl(t, .65, .65, 1.1, '#b5733f', 0, 1.85, 0); cyl(t, 0, .72, .45, '#8a4a2a', 0, 2.62, 0);
    box(s, 1.1, .7, .8, '#c8ccd8', 2.35, .35, -2.4); cyl(s, .28, .28, .06, '#555a68', 2.35, .73, -2.4); box(s, .5, .3, .5, '#a8acb8', 2.9, .15, -1.4);
    cyl(s, .03, .03, 2.6, '#444', 1.55, 1.3, -3.1); box(s, .7, .05, .05, '#444', 1.55, 2.4, -3.1); box(s, .5, .05, .05, '#444', 1.55, 2.15, -3.1);
    for (let i = -9; i <= 9; i++) ball(s, .065, glow(['#ffd23f', '#ff8ab0', '#8ae0ff'][(i + 9) % 3]), i * .33, 3.3 - .45 * Math.cos(i / 9 * 1.5), -3.3, { cast: false });
    for (const x of [-3.1, 3.1]) cyl(s, .05, .05, 3.4, '#6a5a50', x, 1.7, -3.3);
    plant(s, -1.3, -3.0, .8);
  },
  beach(s, time) {
    const r = rng('beach');
    ground(s, 'speckle', '#f2d79a', '#e3c27c');
    const sea = time === 'night' ? '#1f4a86' : time === 'sunset' ? '#5a78b8' : '#2fb4d8';
    box(s, 60, .04, 24, sea, 0, .01, -16.5, { r: 0, cast: false });
    for (let i = 0; i < 4; i++) { const w = box(s, 60, .05, .16 - i * .02, '#e8fbff', 0, .03, -4.5 - i * 2.6, { r: 0, cast: false }); w.userData.wave = i + 1; }
    const palm = (x, z, lean) => { let px = x; for (let i = 0; i < 6; i++) { cyl(s, .13 - i * .008, .16 - i * .008, .55, i % 2 ? '#a8743c' : '#96642f', px, .27 + i * .5, z, { rz: -lean * i * .05, n: 8 }); px += lean * i * .03; }
      for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2, g = group(s, px, 3.2, z); g.rotation.y = a; box(g, 1.1, .07, .36, shade('#3fa050', (i % 3) * .1), .55, -.1, 0, { rz: -.35, r: .03 }); box(g, .5, .06, .26, '#4fb05a', 1.22, -.45, 0, { rz: -.85, r: .03 }); }
      ball(s, .14, '#7a4a20', px + .15, 3.05, z + .1); ball(s, .14, '#7a4a20', px - .12, 3.0, z + .15); };
    palm(-2.5, -3.2, 1); palm(2.9, -4.4, -1);
    cyl(s, .04, .04, 1.9, '#f4f4f4', 2.05, .9, -2.4, { rz: -.15 }); for (let i = 0; i < 8; i++) add(s, new THREE.ConeGeometry(.95, .45, 3, 1, true, i / 8 * Math.PI * 2, Math.PI / 4), mat(i % 2 ? '#fff4e0' : '#ff5c6c', { side: THREE.DoubleSide }), 2.19, 1.95, -2.4, { rz: -.15 });
    box(s, 1.1, .04, .7, '#4ac0ff', 2.3, .04, -1.5, { ry: .25 }); box(s, .25, .045, .72, '#fff', 2.3, .05, -1.5, { ry: .25 });
    for (const [x, y, k] of [[-2.1, .2, .45], [-2.1, .52, .3], [-1.65, .12, .24]]) cyl(s, k * .7, k * .8, k, '#e0b868', x, y, -2.3);
    for (const x of [-2.25, -1.95]) cyl(s, 0, .09, .18, '#d8a850', x, .78, -2.3, { n: 4 });
    for (let i = 0; i < 26; i++) ball(s, .05 + r() * .05, ['#fff0e0', '#ffb0a0', '#c8a878'][i % 3], (i % 2 ? 1 : -1) * (1.7 + r() * 2.5), .03, -3 + r() * 5, { s: [1, .5, .8], cast: false });
    ball(s, .28, '#ff5c6c', -2.4, .28, -1.2); add(s, new THREE.TorusGeometry(.27, .05, 8, 24), '#fff', -2.4, .28, -1.2, { rx: 1.3 });
    hills(s, '#5a9a6a', -30, 4);
  },
  basement(s, time) {
    const r = rng('base');
    room(s, '#a8788a', '#6a4a52', 'speckle', '#8a8490', '#736e7c');
    for (let y = .3; y < 3; y += .34) for (let x = -3.6 + (Math.round(y / .34) % 2) * .34; x < 3.6; x += .72) if (r() < .42) box(s, .66, .28, .04, shade('#b0604c', (r() - .5) * .3), x, y, WALL + .02, { r: .02, cast: false });
    for (const y of [3.6, 3.95]) cyl(s, .09, .09, 12, y > 3.7 ? '#c87a3c' : '#6a9a8a', 0, y, WALL + .25, { rz: Math.PI / 2 }); cyl(s, .09, .09, 3.6, '#c87a3c', 2.75, 1.8, WALL + .25);
    for (const x of [-1.2, .8, 2.75]) add(s, new THREE.TorusGeometry(.14, .04, 8, 20), '#d8443c', x, 3.6, WALL + .38);
    cyl(s, .55, .55, 1.7, '#8a9ab0', -2.3, .85, WALL + .65); ball(s, .55, '#8a9ab0', -2.3, 1.7, WALL + .65, { s: [1, .4, 1] }); box(s, .35, .3, .05, glow('#ff8a3c'), -2.3, .6, WALL + 1.2);
    shelf(s, 1.7, 1.3, 1.6, 'q1'); shelf(s, 1.7, 2.1, 1.6, 'q2'); for (const x of [.92, 2.48]) box(s, .08, 2.6, .34, '#7a5232', x, 1.3, WALL + .2);
    for (const [x, y, z, k] of [[2.45, .35, -2.3, .7], [1.6, .28, -2.6, .55], [2.35, .95, -2.3, .45], [-1.4, .25, -2.7, .5]]) { box(s, k, k, k, '#c8904c', x, y, z, { ry: r() - .5, r: .03 }); }
    // stairs
    for (let i = 0; i < 6; i++) box(s, .9, .22, .4, '#a8774a', -3.2, .11 + i * .3, -.6 - i * .4);
    windowAt(s, time, .1, 2.75, 1.1, .6);
    cyl(s, .015, .015, 4, '#222', -.8, 5.4, -2, { n: 5, cast: false }); ball(s, .16, glow('#ffe890'), -.8, 3.35, -2, { cast: false }); cyl(s, .07, .09, .14, '#555', -.8, 3.52, -2);
    rug(s, '#6a5a9a', 0, -.3, 1.8, 1.3);
  },
};
export const SET_TYPES = Object.keys(S);
export function makeSet(name, time) { const s = group(null); S[name](s, time); return s; }
