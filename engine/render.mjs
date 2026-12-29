#!/usr/bin/env node
// node engine/render.mjs story.json timeline.json out.mp4 [--fps 30] [--still SECONDS out.png]
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { readFile, writeFile, mkdir, rm, rename } from 'node:fs/promises';
import { once } from 'node:events';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import { E } from './enums.mjs';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };

export function validate(story, timeline) {
  const need = (ok, msg) => { if (!ok) throw new Error(msg); };
  const one = (kind, v, where) => need(E[kind].includes(v), `${where}: unknown ${kind} "${v}"`);
  const hex = (v, where) => need(/^#[0-9a-f]{6}$/i.test(v), `${where}: bad colour "${v}"`);
  need(Array.isArray(story.cast) && story.cast.length, 'story: no cast');
  need(Array.isArray(story.shots) && story.shots.length, 'story: no shots');
  const cast = new Set();
  for (const c of story.cast) {
    cast.add(c.id);
    for (const k of ['hair', 'top', 'accessory']) one(k, c[k], `cast ${c.id}`);
    for (const k of ['skin', 'hair_color', 'top_color', 'bottom_color']) hex(c[k], `cast ${c.id}`);
    need(c.scale > 0 && c.scale < 3, `cast ${c.id}: bad scale`);
  }
  for (const s of story.shots) {
    const w = `shot ${s.id}`;
    one('set', s.set, w); one('time', s.time, w); one('effect', s.effect, w);
    one('move', s.camera?.move, w); one('framing', s.camera?.framing, w);
    const ids = new Set(['set']);
    for (const a of s.actors) {
      need(cast.has(a.id), `${w}: unknown actor "${a.id}"`); ids.add(a.id);
      one('spot', a.spot, w); one('emotion', a.emotion, w); one('action', a.action, w);
      need(['camera', 'left', 'right', 'away'].includes(a.facing) || cast.has(a.facing), `${w}: unknown facing "${a.facing}"`);
      if (a.tint != null) hex(a.tint, w);
    }
    for (const p of s.props) { one('prop', p.type, w); one('spot', p.spot, w); hex(p.color, w); need(p.scale > 0, `${w}: bad prop scale`); ids.add(p.id); }
    need(ids.has(s.camera.target), `${w}: camera target "${s.camera.target}" is not in the shot`);
    need(timeline.shots?.some(t => t.id === s.id && t.end > t.start), `timeline: no timing for shot ${s.id}`);
  }
  for (const t of timeline.shots) need(story.shots.some(s => s.id === t.id), `timeline: shot ${t.id} is not in the story`);
  need(timeline.duration > 0 && Array.isArray(timeline.words), 'timeline: missing duration or words');
}

export async function openPage() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'],
  });
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => m.type() === 'error' && errors.push(m.text()));
    await page.route('http://engine.local/**', async route => {
      const file = path.join(ROOT, path.normalize(decodeURIComponent(new URL(route.request().url()).pathname)));
      const type = TYPES[path.extname(file)];
      try { await route.fulfill({ body: await readFile(file), contentType: type }); }
      catch { await route.fulfill({ status: 404, body: 'not found' }); }
    });
    await page.goto('http://engine.local/web/index.html');
    await page.waitForFunction('window.ready === true', null, { timeout: 30000 }).catch(() => { throw new Error('page failed to load: ' + errors.join('; ')); });
    return {
      init: (story, timeline) => page.evaluate(([s, t]) => window.init(s, t), [story, timeline]),
      frame: async (t, type = 'image/jpeg') => Buffer.from((await page.evaluate(([t, ty]) => window.frame(t, ty), [t, type])).split(',')[1], 'base64'),
      close: () => browser.close(),
    };
  } catch (e) { await browser.close(); throw e; }
}

async function video(page, timeline, out, fps) {
  const frames = Math.round(timeline.duration * fps);
  const tmp = out + '.part.mp4';
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', String(fps), '-movflags', '+faststart', tmp], { stdio: ['pipe', 'ignore', 'pipe'] });
  let err = '';
  ff.stderr.on('data', d => err += d);
  ff.stdin.on('error', () => {}); // reported through the exit code
  const done = new Promise((res, rej) => { ff.on('error', rej); ff.on('close', res); });
  done.catch(() => {});
  try {
    const t0 = Date.now();
    for (let f = 0; f < frames; f++) {
      if (ff.exitCode !== null) break;
      if (!ff.stdin.write(await page.frame(f / fps))) await Promise.race([once(ff.stdin, 'drain'), done]);
      if (f % (fps * 5) === 0 || f === frames - 1) console.log(`frame ${f + 1}/${frames}  ${((Date.now() - t0) / 1000 / (f + 1)).toFixed(3)} s/frame`);
    }
    ff.stdin.end();
    if (await done !== 0) throw new Error('ffmpeg failed: ' + err.trim().split('\n').pop());
    await rename(tmp, out);
  } finally {
    ff.kill('SIGKILL');
    await rm(tmp, { force: true });
  }
}

async function main(argv) {
  const pos = [];
  let fps = 30, still = null;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--fps') fps = Number(argv[++i]);
    else if (argv[i] === '--still') still = { t: Number(argv[++i]), out: argv[++i] };
    else pos.push(argv[i]);
  }
  const [storyFile, timelineFile, out] = pos;
  if (!storyFile || !timelineFile || (!out && !still)) throw new Error('usage: render.mjs story.json timeline.json out.mp4 [--fps 30] [--still SECONDS out.png]');
  if (!(fps > 0 && fps <= 60)) throw new Error('bad --fps');
  if (still && !(still.t >= 0 && still.out)) throw new Error('bad --still: need SECONDS out.png');
  const json = async f => { try { return JSON.parse(await readFile(f, 'utf8')); } catch (e) { throw new Error(`cannot read ${f}: ${e.message}`); } };
  const story = await json(storyFile), timeline = await json(timelineFile);
  validate(story, timeline);
  const page = await openPage();
  try {
    await page.init(story, timeline);
    const target = still ? still.out : out;
    await mkdir(path.dirname(path.resolve(target)), { recursive: true });
    if (still) await writeFile(target, await page.frame(Math.min(still.t, timeline.duration - 1e-3), 'image/png'));
    else await video(page, timeline, out, fps);
  } finally { await page.close(); }
}

if (import.meta.url === pathToFileURL(process.argv[1]).href)
  main(process.argv.slice(2)).catch(e => { console.error('render: ' + String(e.message).split('\n')[0]); process.exit(1); });
