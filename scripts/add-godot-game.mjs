// Stage a Godot web export (built without thread support) as public/play/<slug>/,
// on the engine every game shares at public/play/engine/: the browser downloads
// and caches godot.wasm once, and each game adds only its .pck.
//
//   node scripts/add-godot-game.mjs <export-dir> <slug>
//
// An export from a different Godot build replaces the shared engine; rebuild the
// other games with the same Godot version then, or they will not start.
import fs from 'node:fs';
import path from 'node:path';

const [exportDir, slug] = process.argv.slice(2);
if (!exportDir || !/^[a-z0-9-]+$/.test(slug ?? '')) {
  console.error('usage: node scripts/add-godot-game.mjs <export-dir> <slug>');
  process.exit(2);
}

const engineDir = 'public/play/engine';
const gameDir = path.join('public/play', slug);
const exe = '/play/engine/godot';
const from = (name) => path.join(exportDir, `index${name}`);
const engineFiles = ['.js', '.wasm', '.audio.worklet.js', '.audio.position.worklet.js'];

fs.mkdirSync(engineDir, { recursive: true });
let replaced = false;
for (const ext of engineFiles) {
  const target = path.join(engineDir, `godot${ext}`);
  const next = fs.readFileSync(from(ext));
  if (!fs.existsSync(target) || !fs.readFileSync(target).equals(next)) {
    fs.writeFileSync(target, next);
    replaced = true;
  }
}

fs.rmSync(gameDir, { recursive: true, force: true });
fs.mkdirSync(gameDir, { recursive: true });
for (const ext of ['.pck', '.png', '.icon.png', '.apple-touch-icon.png']) {
  if (fs.existsSync(from(ext))) fs.copyFileSync(from(ext), path.join(gameDir, `index${ext}`));
}

const html = fs.readFileSync(from('.html'), 'utf8');
const config = /"executable":"index".*?"fileSizes":\{[^}]*\}/s;
if (!config.test(html) || !html.includes('<script src="index.js"></script>')) {
  console.error(`${from('.html')}: not a Godot export page this script knows`);
  process.exit(1);
}
const wasmSize = fs.statSync(from('.wasm')).size;
const pckSize = fs.statSync(from('.pck')).size;
const page = html
  .replace('<script src="index.js"></script>', `<script src="${exe}.js"></script>`)
  .replace('"executable":"index"', `"executable":"${exe}","mainPack":"index.pck"`)
  .replace(
    /"fileSizes":\{[^}]*\}/,
    `"fileSizes":{"index.pck":${pckSize},"${exe}.wasm":${wasmSize}}`
  );
fs.writeFileSync(path.join(gameDir, 'index.html'), page);

console.log(`${gameDir}: staged (${(pckSize / 1e6).toFixed(1)} MB pack)`);
if (replaced) console.log(`${engineDir}: engine updated from this export`);
