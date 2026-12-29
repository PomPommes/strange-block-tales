import { THREE, add, box, cyl, ball, group, shade, glow, mat, canvasTex } from './kit.js';

export const SMALL = new Set(['book', 'phone', 'cake', 'key', 'clock', 'lamp', 'box', 'bucket']);

// every prop sits on y=0, faces +z
const P = {
  suitcase(g, c) {
    box(g, 1.05, .74, .38, c, 0, .43, 0, { r: .12 });
    for (const x of [-.3, .3]) box(g, .11, .78, .41, shade(c, -.35), x, .43, 0, { r: .03 });
    add(g, new THREE.TorusGeometry(.17, .045, 8, 20, Math.PI), '#3a2a22', 0, .8, 0);
    for (const x of [-.3, .3]) box(g, .09, .1, .05, '#ffcf4a', x, .7, .2);
    box(g, .2, .14, .03, '#fff1d0', .06, .36, .2, { rz: -.2 });
    for (const x of [-.4, .4]) ball(g, .07, '#2c2c34', x, .06, 0);
  },
  box(g, c) {
    box(g, .8, .66, .7, c, 0, .33, 0, { r: .03 });
    box(g, .18, .675, .71, shade(c, .4), 0, .335, 0, { r: .005 });
    for (const s of [-1, 1]) box(g, .38, .04, .7, shade(c, -.15), s * .52, .72, 0, { rz: s * .55 });
  },
  door(g, c) {
    box(g, 1.3, 2.7, .14, '#f4ead8', 0, 1.35, -.04);
    box(g, 1.08, 2.55, .16, c, 0, 1.28, .01);
    for (const y of [.7, 1.85]) box(g, .7, .82, .04, shade(c, -.18), 0, y, .095, { r: .02 });
    ball(g, .08, '#ffcf4a', .38, 1.25, .14);
  },
  bed(g, c) {
    box(g, 2.3, .3, 1.25, '#8a5a36', 0, .25, 0);
    box(g, 2.2, .26, 1.18, '#fbf6ee', 0, .52, 0, { r: .1 });
    box(g, 1.45, .2, 1.24, c, -.4, .61, 0, { r: .08 }); box(g, .16, .22, 1.25, shade(c, .5), .34, .62, 0);
    box(g, .46, .2, .85, '#ffffff', .78, .72, 0, { r: .09 });
    box(g, .16, 1.15, 1.3, '#6f4426', 1.19, .575, 0); box(g, .16, .72, 1.3, '#6f4426', -1.19, .36, 0);
  },
  table(g, c) {
    box(g, 1.45, .12, .9, c, 0, .82, 0);
    for (const x of [-.6, .6]) for (const z of [-.33, .33]) box(g, .12, .78, .12, shade(c, -.25), x, .39, z, { r: .02 });
  },
  chair(g, c) {
    box(g, .72, .1, .68, c, 0, .48, 0);
    for (const x of [-.29, .29]) { for (const z of [-.27, .27]) box(g, .09, .46, .09, shade(c, -.25), x, .23, z, { r: .02 }); box(g, .09, .72, .09, shade(c, -.25), x, .86, -.3, { r: .02 }); }
    box(g, .7, .3, .08, c, 0, 1.08, -.3);
  },
  lamp(g, c) {
    cyl(g, .24, .28, .08, '#4a3b55', 0, .04, 0); cyl(g, .04, .04, .9, '#4a3b55', 0, .5, 0);
    cyl(g, .24, .44, .42, mat(c, { emissive: c, emissiveIntensity: .55 }), 0, 1.1, 0, { cast: false });
    ball(g, .13, glow('#ffedb0'), 0, .92, 0, { cast: false });
  },
  book(g, c) {
    const b = group(g, 0, .36, 0); b.rotation.set(-.12, .25, .05);
    box(b, .52, .7, .16, c, 0, 0, 0, { r: .02 }); box(b, .49, .66, .12, '#fdf6e0', .035, 0, 0, { r: .01 });
    box(b, .5, .7, .02, c, 0, 0, .085); box(b, .3, .09, .02, '#ffd23f', 0, .17, .1); box(b, .2, .2, .02, '#ffd23f', 0, -.1, .1, { rz: Math.PI / 4 });
  },
  phone(g, c) {
    const b = group(g, 0, .4, 0); b.rotation.x = -.15;
    box(b, .42, .78, .09, c, 0, 0, 0, { r: .06 });
    box(b, .35, .66, .02, glow('#8fe0ff'), 0, 0, .05, { r: .01 });
    for (const [y, w] of [[.18, .24], [.06, .18], [-.06, .22]]) box(b, w, .05, .01, '#ffffff', 0, y, .065);
  },
  cake(g, c) {
    cyl(g, .5, .5, .05, '#f4f4fa', 0, .03, 0, { n: 24 });
    cyl(g, .42, .42, .28, c, 0, .2, 0, { n: 24 }); cyl(g, .44, .44, .07, '#fff6ea', 0, .37, 0, { n: 24 });
    cyl(g, .28, .28, .22, c, 0, .5, 0, { n: 20 }); cyl(g, .3, .3, .06, '#fff6ea', 0, .63, 0, { n: 20 });
    for (let i = 0; i < 9; i++) { const a = i * .7; ball(g, .055, '#e8334f', Math.sin(a) * .36, .43, Math.cos(a) * .36); }
    cyl(g, .03, .03, .2, '#5ac8ff', 0, .76, 0); ball(g, .05, glow('#ffb02e'), 0, .9, 0, { s: [1, 1.5, 1], cast: false });
  },
  bucket(g, c) {
    cyl(g, .37, .27, .55, c, 0, .28, 0, { n: 16 }); add(g, new THREE.TorusGeometry(.37, .035, 8, 24), shade(c, -.3), 0, .55, 0, { rx: Math.PI / 2 });
    cyl(g, .34, .34, .02, '#6fd0f5', 0, .555, 0); add(g, new THREE.TorusGeometry(.37, .02, 6, 20, Math.PI), '#9a9aa8', 0, .55, 0);
  },
  sign(g, c) {
    box(g, .12, 1.2, .12, '#7a5232', 0, .6, 0);
    box(g, 1.15, .72, .1, c, 0, 1.42, .02);
    box(g, .98, .56, .02, '#fff4dc', 0, 1.42, .075);
    box(g, .48, .13, .02, '#d23b3b', -.1, 1.42, .09); box(g, .24, .24, .02, '#d23b3b', .2, 1.42, .09, { rz: Math.PI / 4, r: .01 });
  },
  tree(g, c) {
    cyl(g, .2, .3, 1.3, '#7a5232', 0, .65, 0, { n: 8 });
    for (const [x, y, z, s, f] of [[0, 2.0, 0, 1.35, 0], [-.6, 1.65, .1, .8, -.15], [.6, 1.75, -.1, .85, .12], [.1, 2.75, 0, .85, .22]])
      ball(g, s * .55, shade(c, f), x, y, z);
  },
  car(g, c) {
    box(g, 2.3, .55, 1.15, c, 0, .52, 0, { r: .2 });
    box(g, 1.25, .5, 1.05, c, -.15, 1.0, 0, { r: .2 });
    for (const x of [-.45, .14]) box(g, .46, .3, 1.07, '#bfe8ff', x, 1.02, 0, { r: .06 });
    for (const x of [-.72, .72]) for (const z of [-.55, .55]) { cyl(g, .3, .3, .2, '#26262e', x, .3, z, { rx: Math.PI / 2, n: 18 }); cyl(g, .12, .12, .22, '#d8d8e0', x, .3, z, { rx: Math.PI / 2 }); }
    for (const z of [-.35, .35]) { ball(g, .1, glow('#fff0a0'), 1.14, .55, z); ball(g, .08, '#e83a3a', -1.14, .55, z); }
  },
  balloon(g, c) {
    ball(g, .42, mat(c, { emissive: c, emissiveIntensity: .25 }), 0, 1.95, 0, { s: [1, 1.2, 1] });
    ball(g, .1, '#ffffff', -.16, 2.17, .34, { s: [.8, 1.3, .4], cast: false });
    cyl(g, 0, .09, .12, c, 0, 1.43, 0, { n: 6 });
    cyl(g, .012, .012, 1.35, '#f0f0f0', 0, .72, 0, { n: 5 }); box(g, .2, .1, .2, '#8a5a36', 0, .05, 0);
  },
  key(g, c) {
    const k = group(g, 0, .42, 0); k.rotation.z = .35;
    add(k, new THREE.TorusGeometry(.2, .075, 10, 24), c, -.28, 0, 0);
    box(k, .66, .11, .11, c, .22, 0, 0); box(k, .1, .22, .1, c, .48, -.13, 0, { r: .02 }); box(k, .09, .16, .1, c, .32, -.1, 0, { r: .02 });
  },
  mirror(g, c) {
    const m = group(g, 0, 0, 0);
    ball(m, .55, c, 0, 1.25, 0, { s: [1.05, 1.75, .18] });
    ball(m, .47, mat('#bfe4f5', { emissive: '#5a7f9a' }), 0, 1.25, .06, { s: [1.03, 1.8, .13] });
    for (const [x, y, h] of [[-.16, 1.5, .5], [-.02, 1.38, .26]]) box(m, .06, h, .02, glow('#ffffff'), x, y, .14, { rz: -.5 });
    for (const s of [-1, 1]) box(m, .1, .6, .34, shade(c, -.3), s * .38, .25, 0, { rz: s * .35 });
  },
  clock(g, c, t) {
    cyl(g, .5, .5, .2, c, 0, .62, 0, { rx: Math.PI / 2, n: 28 });
    cyl(g, .41, .41, .02, '#fffaf0', 0, .62, .11, { rx: Math.PI / 2, n: 28 });
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; box(g, .03, .07, .02, '#33283c', Math.sin(a) * .33, .62 + Math.cos(a) * .33, .125, { rz: -a, r: 0 }); }
    for (const [len, sp] of [[.3, 2.2], [.2, .35]]) { const h = group(g, 0, .62, len > .25 ? .14 : .15); box(h, .045, len, .02, '#c22f3f', 0, len / 2, 0, { r: 0 }); h.userData.anim = t => h.rotation.z = -t * sp; }
    for (const s of [-1, 1]) { box(g, .12, .2, .16, c, s * .3, .09, 0); ball(g, .14, shade(c, .3), s * .34, 1.08, 0); }
  },
  ball(g, c) {
    const b = group(g, 0, .38, 0);
    ball(b, .38, c, 0, 0, 0);
    add(b, new THREE.TorusGeometry(.372, .035, 8, 32), '#ffffff', 0, 0, 0, { rx: 1.2 });
    add(b, new THREE.TorusGeometry(.372, .035, 8, 32), '#ffffff', 0, 0, 0, { ry: 1.2 });
  },
  trash_can(g, c) {
    cyl(g, .42, .36, .9, c, 0, .46, 0, { n: 16 });
    for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; box(g, .05, .66, .05, shade(c, -.25), Math.sin(a) * .39, .46, Math.cos(a) * .39); }
    cyl(g, .47, .47, .1, shade(c, .2), 0, .96, 0, { n: 16 }); box(g, .22, .09, .09, shade(c, -.3), 0, 1.06, 0);
  },
  monster(g, c) {
    const m = group(g);
    box(m, 1.25, 1.35, .95, c, 0, .85, 0, { r: .42 });
    for (const s of [-1, 1]) {
      cyl(m, 0, .17, .5, '#fff0c8', s * .42, 1.68, 0, { rz: -s * .45, n: 8 });
      box(m, .34, .24, .5, shade(c, -.3), s * .34, .12, .12, { r: .1 });
      const arm = group(m, s * .66, 1.0, 0); box(arm, .24, .7, .28, shade(c, -.12), s * .05, -.25, 0, { r: .1 }); arm.userData.anim = t => arm.rotation.z = s * (.35 + .18 * Math.sin(t * 3 + s));
      ball(m, .19, glow('#fff6a0'), s * .24, 1.17, .45, { s: [1, 1.15, .6] }); ball(m, .08, '#24122c', s * .22, 1.16, .57);
      box(m, .36, .09, .08, shade(c, -.45), s * .26, 1.43, .49, { rz: s * .35 });
    }
    box(m, .72, .3, .1, '#3a0f20', 0, .67, .46, { r: .08 });
    for (let i = -2; i <= 2; i++) cyl(m, .06, 0, .15, '#ffffff', i * .13, .76, .52, { n: 4 });
    m.userData.anim = t => m.scale.set(1 + .025 * Math.sin(t * 2.5), 1 - .03 * Math.sin(t * 2.5), 1);
  },
  gate(g, c) {
    for (const x of [-1.15, 1.15]) { box(g, .34, 2.4, .34, '#8d8794', x, 1.2, 0); box(g, .46, .16, .46, '#a9a3b0', x, 2.46, 0); ball(g, .17, glow('#ffd98a'), x, 2.68, 0); }
    for (let i = -4; i <= 4; i++) { const h = 1.75 + .35 * Math.cos(i / 4 * 1.4); box(g, .075, h, .075, c, i * .22, h / 2 + .08, 0, { r: .02 }); cyl(g, 0, .08, .18, '#ffcf4a', i * .22, h + .16, 0, { n: 4 }); }
    for (const y of [.35, 1.45]) box(g, 1.96, .09, .1, shade(c, .15), 0, y, 0, { r: .02 });
  },
};
export const PROP_TYPES = Object.keys(P);
export function makeProp(type, color, t) {
  const g = group(null);
  P[type](g, color);
  return g;
}
