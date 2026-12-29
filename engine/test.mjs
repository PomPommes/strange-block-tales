// node engine/test.mjs : every contract enum is supported and renders, plus one still through the CLI.
import assert from 'node:assert/strict';
import { readFileSync, rmSync } from 'node:fs';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { openPage, validate } from './render.mjs';
import { E } from './enums.mjs';

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..');
const read = f => readFileSync(path.join(root, f), 'utf8');
const contract = read('CONTRACT.md');

// enum lists match the contract text
const after = re => contract.match(re)[1].split(/[\s|]+/).filter(s => /^[a-z_]+$/.test(s));
const same = (kind, got) => assert.deepEqual([...E[kind]].sort(), got.sort(), kind);
same('set', after(/^sets: (.*)$/m));
same('emotion', after(/^emotions: (.*)$/m));
same('action', after(/^actions: ([a-z_ ]+)/m));
same('prop', after(/^props: (.*)$/m));
for (const k of ['move', 'framing', 'effect', 'hair', 'top', 'accessory', 'time']) same(k, contract.match(new RegExp(`"${k}": "([^"]+)"`))[1].replace(/[<>]/g, '').split('|'));

// every value renders
const story = JSON.parse(read('fixtures/story.json'));
const base = story.cast[0];
const page = await openPage();
try {
  const n = Math.max(...Object.values(E).map(v => v.length));
  const pick = (k, i) => E[k][i % E[k].length];
  for (let i = 0; i < n; i++) {
    const s = {
      cast: [{ ...base, hair: pick('hair', i), top: pick('top', i), accessory: pick('accessory', i) }],
      shots: [{ id: 's01', set: pick('set', i), time: pick('time', i), effect: pick('effect', i),
        camera: { move: pick('move', i), framing: pick('framing', i), target: 'p' },
        actors: [{ id: base.id, spot: pick('spot', i), facing: 'camera', emotion: pick('emotion', i), action: pick('action', i), tint: null }],
        props: [{ id: 'p', type: pick('prop', i), spot: pick('spot', i + 1), color: '#cc5544', scale: 1 }] }],
    };
    const t = { duration: 2, shots: [{ id: 's01', start: 0, end: 2 }], words: [] };
    validate(s, t);
    await page.init(s, t);
    assert.ok((await page.frame(1)).length > 20000, `combination ${i} rendered blank`);
  }
} finally { await page.close(); }

// CLI still works, and a bad value is a clear error
const png = path.join(tmpdir(), `engine-test-${process.pid}.png`);
const args = [path.join(here, 'render.mjs'), path.join(root, 'fixtures/story.json'), path.join(root, 'fixtures/timeline.json')];
execFileSync('node', [...args, '--still', '5', png]);
assert.equal(readFileSync(png).subarray(1, 4).toString(), 'PNG');
rmSync(png);
const bad = JSON.parse(read('fixtures/story.json'));
bad.shots[0].set = 'moon';
assert.throws(() => validate(bad, JSON.parse(read('fixtures/timeline.json'))), /unknown set "moon"/);
const r = spawnSync('node', [args[0], 'nope.json', 'nope.json', 'x.mp4'], { encoding: 'utf8' });
assert.ok(r.status !== 0 && r.stderr.startsWith('render: cannot read'));
console.log('ok');
