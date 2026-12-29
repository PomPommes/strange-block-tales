// Contact sheets for eyeballing every set, emotion, hair, action and prop: node engine/sheets.mjs [name...]
import { openPage, validate } from './render.mjs';
import { E } from './enums.mjs';
import { writeFile, mkdir, mkdtemp, rm } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import path from 'node:path';

const OUT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../out/engine-check');
const who = (o = {}) => ({ id: 'mia', role: 'narrator', voice: 'narrator', scale: 1, skin: '#f8c79c', hair: 'messy', hair_color: '#6b3a1a', top: 'hoodie', top_color: '#8a3fd0', bottom_color: '#2b3350', accessory: 'none', ...o });
const actor = (o = {}) => ({ id: 'mia', spot: 'center', facing: 'camera', emotion: 'happy', action: 'idle', tint: null, ...o });
const shot = (o = {}) => ({ set: 'living_room', time: 'day', camera: { move: 'static', framing: 'medium', target: 'mia' }, actors: [actor()], props: [], effect: 'none', ...o });
const cam = (framing, target) => ({ move: 'static', framing, target });

const colors = { suitcase: '#b0413e', box: '#c8904c', door: '#4a7fc8', bed: '#e8604c', table: '#a8704a', chair: '#e0a040', lamp: '#ffc45a', book: '#3f8a5a', phone: '#2c2c38', cake: '#f4a6c0', bucket: '#4a90d9', sign: '#8a5a36', tree: '#4f9e48', car: '#e8443c', balloon: '#ff4f6a', key: '#ffc830', mirror: '#c89040', clock: '#4ab0a0', ball: '#f08030', trash_can: '#7a8a9a', monster: '#8a5cd0', gate: '#444a55' };
const styles = E.top;
const SHEETS = {
  sets: E.set.map((s, i) => [s, shot({ set: s, camera: cam('wide', 'mia') }), {}, 'day']),
  'sets-sunset': E.set.map(s => [s, shot({ set: s, time: 'sunset', camera: cam('wide', 'mia') })]),
  'sets-night': E.set.map(s => [s, shot({ set: s, time: 'night', camera: cam('wide', 'mia') })]),
  emotions: E.emotion.map(e => [e, shot({ camera: cam('close', 'mia'), actors: [actor({ emotion: e })] })]),
  hair: E.hair.map(h => [h, shot({ set: 'park', camera: cam('close', 'mia'), actors: [actor({ facing: 'camera' })] }), { hair: h, top_color: '#2fa38a' }]),
  'hair-side': E.hair.map(h => [h, shot({ set: 'park', camera: cam('close', 'mia'), actors: [actor({ facing: 'right' })] }), { hair: h, top_color: '#e8604c' }]),
  'tops-accessories': [...styles.map(v => [v, shot({ camera: cam('medium', 'mia') }), { top: v }]), ...E.accessory.map(v => [v, shot({ camera: cam('medium', 'mia') }), { accessory: v, top: 'tshirt' }])],
  actions: E.action.map(a => [a, shot({ set: a === 'shadow_act' ? 'bedroom' : 'school_hall', camera: cam('wide', 'mia'), actors: [actor({ action: a, facing: ['walk', 'run', 'point'].includes(a) ? 'right' : 'camera' })] })]),
  props: E.prop.map(p => [p, shot({ set: 'park', camera: cam('medium', 'p'), actors: [], props: [{ id: 'p', type: p, spot: 'center', color: colors[p], scale: 1 }] })]),
  moves: E.effect.map((e, i) => [e, shot({ set: 'street', time: 'sunset', effect: e, camera: { move: E.move[i], framing: 'wide', target: 'mia' } })]),
};

await mkdir(OUT, { recursive: true });
const page = await openPage();
const tmp = await mkdtemp(path.join(tmpdir(), 'sheet-'));
try {
  for (const [name, cells] of Object.entries(SHEETS)) {
    if (process.argv.length > 2 && !process.argv.includes(name)) continue;
    let n = 0;
    for (const [label, sh, castOver = {}] of cells) {
      const story = { cast: [who(castOver)], shots: [{ id: 's01', ...sh }] };
      const timeline = { duration: 4, shots: [{ id: 's01', start: 0, end: 4 }], words: [{ w: label, start: 0, end: 4, shot: 's01' }] };
      validate(story, timeline);
      await page.init(story, timeline);
      await writeFile(path.join(tmp, `${name}-${String(n++).padStart(2, '0')}.png`), await page.frame(1.42, 'image/png'));
    }
    const cols = n > 12 ? 6 : n > 10 ? 4 : 5, rows = Math.ceil(n / cols);
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(tmp, `${name}-%02d.png`), '-vf', `scale=360:640,tile=${cols}x${rows}:padding=6:color=black`, '-frames:v', '1', path.join(OUT, `${name}.jpg`)]);
    console.log(path.join(OUT, `${name}.jpg`));
  }
} finally { await page.close(); await rm(tmp, { recursive: true, force: true }); }
