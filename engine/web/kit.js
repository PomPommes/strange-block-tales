import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE };

export const rng = str => { // deterministic mulberry32 seeded by a string
  let a = 2166136261;
  for (const c of str) a = Math.imul(a ^ c.charCodeAt(0), 16777619);
  return () => {
    a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
};

const mats = new Map();
export const mat = (color, o) => {
  if (o) return new THREE.MeshLambertMaterial({ color, ...o });
  if (!mats.has(color)) mats.set(color, new THREE.MeshLambertMaterial({ color }));
  return mats.get(color);
};
export const glow = color => mat('#000000', { emissive: new THREE.Color(color) });
export const shade = (hex, f) => { // f<0 darker, f>0 lighter
  const c = new THREE.Color(hex);
  return '#' + c.lerp(new THREE.Color(f < 0 ? '#000000' : '#ffffff'), Math.abs(f)).getHexString();
};

const geos = new Map();
const cached = (k, f) => geos.get(k) || (geos.set(k, f()), geos.get(k));

export function add(parent, geo, color, x = 0, y = 0, z = 0, o = {}) {
  const m = new THREE.Mesh(geo, typeof color === 'string' ? mat(color) : color);
  m.position.set(x, y, z);
  if (o.rx) m.rotation.x = o.rx;
  if (o.ry) m.rotation.y = o.ry;
  if (o.rz) m.rotation.z = o.rz;
  if (o.s) m.scale.set(...o.s);
  m.castShadow = o.cast !== false;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
// rounded box; r = corner radius
export const box = (p, w, h, d, color, x, y, z, o = {}) => {
  const r = Math.min(o.r ?? 0.05, w / 2.01, h / 2.01, d / 2.01);
  return add(p, cached(`b${w},${h},${d},${r}`, () => r > 0.004 ? new RoundedBoxGeometry(w, h, d, 2, r) : new THREE.BoxGeometry(w, h, d)), color, x, y, z, o);
};
export const cyl = (p, rt, rb, h, color, x, y, z, o = {}) =>
  add(p, cached(`c${rt},${rb},${h},${o.n || 14}`, () => new THREE.CylinderGeometry(rt, rb, h, o.n || 14)), color, x, y, z, o);
export const ball = (p, r, color, x, y, z, o = {}) =>
  add(p, cached(`s${r}`, () => new THREE.SphereGeometry(r, 16, 12)), color, x, y, z, o);
export const group = (p, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); p && p.add(g); return g; };

export function canvasTex(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  t.anisotropy = 4;
  return t;
}
