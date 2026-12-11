import assert from 'node:assert/strict';
import { before, test } from 'node:test';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { games, playUrl } from '../src/lib/games.ts';

// Test a fresh production build, not stale files left by a previous preview.
before(() => {
  execFileSync(process.execPath, ['node_modules/astro/astro.js', 'build'], {
    stdio: 'pipe', timeout: 120_000,
  });
});

const read = (file) => fs.readFileSync(file, 'utf8');
const digest = (bytes, algorithm = 'sha256') => createHash(algorithm).update(bytes).digest('hex');
const playDir = 'public/play/overdrive';

// Inspect the Godot 4.7 PCK directory and each indexed file's MD5. Searching
// tokenized script bytes for words is not a reliable pack-content check.
function readPack(bytes) {
  assert.equal(bytes.toString('ascii', 0, 4), 'GDPC');
  assert.equal(bytes.readUInt32LE(4), 4, 'pinned PCK format');
  assert.deepEqual([8, 12, 16].map(offset => bytes.readUInt32LE(offset)), [4, 7, 2]);
  const flags = bytes.readUInt32LE(20);
  assert.equal(flags & 1, 0, 'directory must not be encrypted');
  const base = flags & 2 ? Number(bytes.readBigUInt64LE(24)) : 0;
  let cursor = Number(bytes.readBigUInt64LE(32));
  assert.ok(cursor >= 112 && cursor < bytes.length, 'valid directory offset');
  const count = bytes.readUInt32LE(cursor);
  cursor += 4;
  assert.ok(count > 0 && count < 1000, 'bounded nonempty resource index');
  const entries = [];
  for (let index = 0; index < count; index += 1) {
    const length = bytes.readUInt32LE(cursor);
    cursor += 4;
    assert.ok(length > 0 && length < 4096);
    const name = bytes.toString('utf8', cursor, cursor + length).replace(/\0+$/, '');
    cursor += length;
    const offset = base + Number(bytes.readBigUInt64LE(cursor));
    const size = Number(bytes.readBigUInt64LE(cursor + 8));
    const md5 = bytes.toString('hex', cursor + 16, cursor + 32);
    const fileFlags = bytes.readUInt32LE(cursor + 32);
    cursor += 36;
    assert.equal(fileFlags, 0, `unencrypted file ${name}`);
    assert.ok(offset >= base && offset + size <= bytes.length, `file bounds: ${name}`);
    assert.equal(digest(bytes.subarray(offset, offset + size), 'md5'), md5, `integrity: ${name}`);
    entries.push(name);
  }
  return entries;
}

test('Overdrive has an accurate free starting-loadout entry and honest device controls', () => {
  assert.deepEqual(games.map(game => game.slug), ['hooray-racing', 'sunbreak', 'catch-the-coin', 'overdrive']);
  const game = games.find(game => game.slug === 'overdrive');
  assert.equal(game.name, 'Hooray Overdrive');
  assert.equal(game.orientation, 'landscape');
  assert.equal(playUrl(game), '/play/overdrive/');
  assert.match(game.description, /five bikers/i);
  assert.match(game.description, /four weapons/i);
  assert.match(game.description, /Warden/);
  assert.match(game.touch.join(' '), /keyboard required/i);
  assert.match(game.touch.join(' '), /no touch riding controls/i);
  for (const control of ['Q / E', '1–4', 'Enter', 'A / D', 'Space', 'Shift', 'Escape', '1–3']) {
    assert.ok(game.keyboard.join(' ').includes(control), control);
  }
});

test('new Web shell uses unchanged shared-engine paths and accurate byte sizes', () => {
  const html = read(`${playDir}/index.html`);
  const config = JSON.parse(html.match(/const GODOT_CONFIG = (\{[^\n]*\});/)[1]);
  assert.equal(config.executable, '/play/engine/godot');
  assert.equal(config.mainPack, 'index.pck');
  assert.equal(config.experimentalVK, false);
  assert.ok(html.includes('<script src="/play/engine/godot.js"></script>'));
  assert.equal(config.fileSizes['index.pck'], fs.statSync(`${playDir}/index.pck`).size);
  assert.equal(config.fileSizes['/play/engine/godot.wasm'], fs.statSync('public/play/engine/godot.wasm').size);
  assert.ok(!html.includes('<script src="index.js"></script>'));
  assert.ok(html.includes('const GODOT_THREADS_ENABLED = false;'), 'single-threaded export shell');
  assert.deepEqual(config.gdextensionLibs, []);
  for (const ext of ['.js', '.wasm', '.audio.worklet.js', '.audio.position.worklet.js']) {
    assert.ok(fs.statSync(`public/play/engine/godot${ext}`).size > 0);
    assert.equal(fs.existsSync(`${playDir}/index${ext}`), false, 'no duplicate engine');
  }
});

test('PCK has valid resource integrity and excludes addons, test fixtures and reports', () => {
  const entries = readPack(fs.readFileSync(`${playDir}/index.pck`));
  assert.ok(entries.includes('project.binary'));
  assert.ok(entries.includes('main.tscn.remap'));
  assert.ok(entries.some(name => name.startsWith('scripts/core/ride.')));
  for (const name of entries) {
    assert.ok(!/(^|\/)(addons|tests|e2e|reports|build)\//.test(name), `unexpected shipped resource: ${name}`);
  }
});

test('fresh Astro output lists Overdrive and preserves lazy instructions-first play', () => {
  const listing = read('dist/games/index.html');
  const detail = read('dist/games/overdrive/index.html');
  assert.ok(listing.includes('href="/games/overdrive"'));
  assert.ok(listing.includes('src="/assets/images/games/overdrive.png"'));
  assert.match(listing, /[Tt]ouch support varies/);
  assert.ok(detail.includes('data-src="/play/overdrive/"'));
  assert.ok(!detail.includes(' src="/play/overdrive/"'), 'iframe only loads after Play');
  assert.ok(detail.includes('href="/play/overdrive/"'), 'full-screen link');
  assert.ok(detail.includes('data-play'));
  assert.match(detail, /keyboard required/i);
  assert.ok(detail.includes('landscape'));
  assert.equal(digest(fs.readFileSync('dist/play/overdrive/index.pck')), digest(fs.readFileSync(`${playDir}/index.pck`)));
  const png = fs.readFileSync('public/assets/images/games/overdrive.png');
  assert.equal(png.subarray(0, 8).toString('hex'), '89504e470d0a1a0a');
  assert.ok(png.readUInt32BE(16) >= 320 && png.readUInt32BE(20) >= 200, 'real screenshot dimensions');
  assert.equal(digest(fs.readFileSync('dist/assets/images/games/overdrive.png')), digest(png));
});
