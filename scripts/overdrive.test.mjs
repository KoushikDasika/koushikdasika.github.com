import assert from 'node:assert/strict';
import { before, test } from 'node:test';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { games, playUrl } from '../src/lib/games.ts';
import { gamePrompts } from '../src/lib/game-prompts.ts';

// Test a fresh production build, not stale files left by a previous preview.
before(() => {
  execFileSync(process.execPath, ['node_modules/astro/bin/astro.mjs', 'build'], {
    stdio: 'pipe', timeout: 120_000,
  });
});

const read = (file) => fs.readFileSync(file, 'utf8');
const digest = (bytes, algorithm = 'sha256') => createHash(algorithm).update(bytes).digest('hex');
const playDir = 'public/play/overdrive';
// Exported from games/overdrive/game at hooray_racing commit sourceCommit with
// Godot 4.7.2; public/play/overdrive/export-receipt.md records how.
const sourceCommit = '94a10adcad00b0a11633e19e5e5126d80af1443c';
const overdrivePackHash = 'c34db954429a00b31fcfac200d2d2ae37f5cbf9ee7026cda7db9837aff8544b9';
const engineHashes = {
  '.js': '33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba',
  '.wasm': 'fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0',
  '.audio.worklet.js': '5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3',
  '.audio.position.worklet.js': 'be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8',
};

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

test('blog preserves recorded prompt wording and distinguishes missing history from PR summaries', () => {
  const source = read('src/content/blog/hooray-harness-godot.mdx');
  const blog = read('dist/blog/hooray-harness-godot/index.html');
  const qwenRacingPrompts = gamePrompts['hooray-racing'].filter(prompt => prompt.model === 'Qwen4 35B-A3B, run locally');
  assert.equal(qwenRacingPrompts.length, 2, 'both recorded Qwen follow-ups');
  for (const prompt of [
    ...qwenRacingPrompts,
    gamePrompts.overdrive[0],
    ...gamePrompts.overdrive.filter(prompt => /^The HUD text covers|^The overdrive should be the normal speed/.test(prompt.text)),
  ]) {
    assert.ok(source.includes(`> ${prompt.text}\n`), 'excerpt matches existing prompt record exactly');
  }
  assert.ok(source.includes('> ours should have varied shapes and sand physics\n'));
  assert.match(source, /not all verbatim chat\ntranscripts/);
  assert.match(source, /not a complete prompt history/);
  assert.match(source, /haven't located an\nauthentic Qwen prompt for a fourth Overdrive level/);
  for (const path of [
    '/games/hooray-racing/#how-it-was-made',
    '/games/overdrive/#how-it-was-made',
    '/games/pixel-fill/',
  ]) {
    assert.ok(blog.includes(`href="${path}"`), `rendered game-history link: ${path}`);
  }
  for (const number of [17, 18, 29, 30, 31, 32]) {
    assert.ok(blog.includes(`href="https://github.com/KoushikDasika/hooray_racing/pull/${number}"`));
  }
  assert.ok(blog.includes('href="https://github.com/KoushikDasika/koushikdasika.github.com/blob/beadwork/issues/site-waf.json"'));
  assert.ok(blog.includes('Which game got a fourth level?'));
  assert.ok(blog.includes('not a complete prompt history'));
});

test('Overdrive prompt history is grouped into rounds of iteration', () => {
  const prompts = gamePrompts.overdrive;
  const rounds = prompts.filter(prompt => prompt.session).map(prompt => prompt.session.title);
  assert.deepEqual(rounds, [
    'Round 1: the MVP',
    'Round 2: phone controls, HUD and bullet hell',
    'Rounds 3 and 4: planning',
    'Rounds 3 and 4: building',
  ]);
  assert.ok(prompts[0].session && prompts[0].first, 'history opens with round 1');
  assert.equal(prompts.filter(prompt => /^The HUD text covers|^The overdrive should be the normal speed/.test(prompt.text)).length, 2);
  const detail = read('dist/games/overdrive/index.html');
  assert.equal((detail.match(/data-prompt-session/g) ?? []).length, rounds.length, 'one heading per round');
  for (const title of rounds) assert.ok(detail.includes(title), `rendered round: ${title}`);
  assert.ok(detail.includes('grouped by round'));
  assert.ok(detail.includes('Claude Code planned and built rounds 3 and 4'));
  assert.ok(detail.includes('Boss fights should take like 2 minutes'));
  const racing = read('dist/games/hooray-racing/index.html');
  assert.ok(!racing.includes('data-prompt-session'), 'games without rounds keep a flat list');
  assert.ok(racing.includes('HoorayHarness built this game with its Godot persona'));
});

test('Ringfall has a two-line hook for a description, not a list of what each build changed', () => {
  // Owner, 2026-12-30: "Change the game description on this page and the /games/ page to a
  // 2 line marketing hook like hooray overdrive". It had grown to 2,500 characters, one
  // "new in this build" at a time. Build notes go in the blog post and the export receipt.
  const game = games.find(game => game.slug === 'ringfall');
  // 122 characters set in two lines on a computer, on /games/ and on the game's own page.
  assert.ok(game.description.length <= 125, `a two-line hook, got ${game.description.length} chars`);
  assert.match(game.description, /pirates/i);
  assert.match(game.description, /four ships/i);
  assert.match(game.description, /nine contracts/i);
  assert.match(game.description, /675 kilometers/);
  assert.match(game.description, /flagship/);
  assert.match(game.description, /dragon/);
  assert.doesNotMatch(game.description, /this build|the build before|new in/i);
});

test('Ringfall\'s page leaves out the how-to-play instructions', () => {
  // Owner, 2026-12-30, about /games/ringfall/: "Leave out the how to play instructions". The page
  // had a goal and about 30 lines of controls for each device, in the card before Play and again
  // under the game. The game teaches itself: it has its own HOW TO PLAY pages.
  const game = games.find(game => game.slug === 'ringfall');
  assert.equal(game.goal, undefined);
  assert.equal(game.touch, undefined);
  assert.equal(game.keyboard, undefined);
  const page = read('dist/games/ringfall/index.html');
  assert.ok(!page.includes('How to play'), 'no How to play section');
  // As attributes: the page's stylesheet still names data-kind, for the other games.
  assert.doesNotMatch(page, / data-(controls|kind="(touch|keyboard)")/, 'no control lists');
  assert.ok(page.includes('data-play'), 'Play is still there');
  assert.ok(page.includes(game.description), 'and so is the hook');
  // Owner, later the same morning: "Put the hook on the game page too". It was only under the
  // game, a scroll away, so the card before Play shows it where another game's goal goes.
  const card = page.match(/<p[^>]* data-hook[^>]*>([^<]*)<\/p>/);
  assert.equal(card?.[1], game.description, 'the hook is in the card before Play');
  assert.ok(!read('dist/games/overdrive/index.html').includes('data-hook'), 'a game with a goal shows its goal there');
  // The other games keep theirs.
  assert.ok(read('dist/games/pixel-fill/index.html').includes('How to play'));
  assert.ok(read('dist/games/overdrive/index.html').includes('data-all-controls'));
});

test('Overdrive has an accurate free starting-loadout entry and honest device controls', () => {
  assert.deepEqual(games.map(game => game.slug), ['hooray-racing', 'sunbreak', 'catch-the-coin', 'overdrive', 'pixel-fill', 'pocket-hole', 'ringfall', 'night-heron']);
  const game = games.find(game => game.slug === 'overdrive');
  assert.equal(game.name, 'Hooray Overdrive');
  assert.equal(game.orientation, 'landscape');
  assert.equal(playUrl(game), '/play/overdrive/');
  // The description and the hook are short arcade copy (owner, 2026-12-16:
  // "the game hook, not this word vomit"); the controls lists and the controls
  // diagram carry how to play.
  assert.ok(game.description.length <= 360, `catchy description, got ${game.description.length} chars`);
  assert.match(game.description, /five bikers/i);
  assert.match(game.description, /four weapons/i);
  // The blurb pitches the finished eight-road campaign (user, 2026-12-16).
  assert.match(game.description, /eight roads/i);
  assert.match(game.description, /Tollmaster/);
  assert.match(game.description, /wheeled road drones/i);
  assert.match(game.description, /aircraft/i);
  assert.match(game.description, /boss at the end of every one/i);
  for (const feature of [/partner/i, /Raiders/, /lock-on salvo/i, /silent/i]) {
    assert.match(game.description, feature);
  }
  assert.doesNotMatch(game.tagline, /one highway|three highways/i, 'four highways ship');
  assert.match(game.description, /road forks/i);
  // Each boss drops its gun, the Grand Toll the best (owner, 2026-12-17).
  assert.match(game.description, /take its gun/i);
  assert.match(game.description, /Grand Toll holds the best gun/);
  assert.ok(game.goal.length <= 100, `the hook is short, got ${game.goal.length} chars`);
  for (const fact of [/Eight roads/, /Eight bosses/, /One tower/, /never brakes/]) {
    assert.match(game.goal, fact);
  }
  assert.doesNotMatch(game.goal, /K hit count|H hull|\+S shield|P your partner/, 'the HUD no longer uses letter codes');
  assert.doesNotMatch(game.goal, /mint safe lane/, 'boss fights no longer mark a safe lane');
  // The controls diagram follows the game's landscape touch layout.
  assert.equal(game.controlsDiagram?.src, '/assets/images/games/overdrive-controls.svg');
  const diagram = read(`public${game.controlsDiagram.src}`);
  assert.match(diagram, /<svg[^>]+viewBox="0 0 1000 484"/);
  for (const label of ['PAUSE', 'AUTO', 'DODGE', 'FIRE', 'NEXT GUN', 'BACKUP', 'hold', 'salvo', 'HP', 'SHIELD']) {
    assert.ok(diagram.includes(label), `diagram labels ${label}`);
  }
  assert.match(game.controlsDiagram.alt, /steering pad.*NEXT GUN.*FIRE.*DODGE.*AUTO.*PAUSE/);
  const page = read('dist/games/overdrive/index.html');
  assert.equal((page.match(/data-controls-diagram/g) ?? []).length, 1, 'diagram once, in the intro card');
  assert.ok(page.includes('data-keys') && page.includes('data-all-controls'), 'keycaps on a computer; the full lists fold away');
  for (const key of ['Space', 'Shift', 'Esc']) assert.ok(game.keys.some(entry => entry.keys.includes(key)), `keycap ${key}`);
  assert.ok(page.includes(`src="${game.controlsDiagram.src}"`));
  assert.equal(read(`dist${game.controlsDiagram.src}`), diagram, 'diagram ships with the page');
  const pixelPage = read('dist/games/pixel-fill/index.html');
  assert.ok(!pixelPage.includes('data-controls-diagram'), 'games without a diagram are unchanged');
  for (const control of [/STORY MODE/, /ARCADE MODE/, /RESUME RUN/, /NEW RUN/, /STAGE SELECT/, /BACKUP/]) {
    assert.match(game.touch.join(' '), control);
  }
  for (const control of [/^M switches between Story and Arcade/m, /^R in the garage resumes/m, /^T steps through STAGE SELECT/m, /BACKUP/]) {
    assert.match(game.keyboard.join('\n'), control);
  }
  for (const control of [/garage/i, /wizard/i, /NEXT/, /BACK/, /READY/, /CHANGE/, /nothing scrolls/i, /left.*right.*pad/i, /hold.*fire/i, /dodge/i, /NEXT GUN/i, /pause/i, /salvage/i, /retry/i]) {
    assert.match(game.touch.join(' '), control);
  }
  assert.doesNotMatch(game.touch.join(' '), /keyboard required|no touch riding controls/i);
  for (const control of [/partner/i, /LOCK/, /seeker/i, /Raider/, /ARC/, /not yet verified/]) {
    assert.match(game.touch.join(' '), control);
  }
  for (const control of ['Q / E', '1–4', 'Enter', 'A / D', 'Space', 'Shift', 'Escape', '1–3']) {
    assert.ok(game.keyboard.join(' ').includes(control), control);
  }
  for (const control of [/^P to choose your partner/m, /salvo/, /^1–4 switches weapons.*5 selects ARC/m, /Raider/]) {
    assert.match(game.keyboard.join('\n'), control);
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
    assert.equal(digest(fs.readFileSync(`public/play/engine/godot${ext}`)), engineHashes[ext], `shared engine unchanged: ${ext}`);
    assert.equal(fs.existsSync(`${playDir}/index${ext}`), false, 'no duplicate engine');
  }
});

test('PCK has valid resource integrity and excludes addons, test fixtures and reports', () => {
  const pack = fs.readFileSync(`${playDir}/index.pck`);
  assert.equal(digest(pack), overdrivePackHash, 'current published Overdrive artifact');
  assert.notEqual(digest(pack), '2dc73e7bbe1c759aad42a4fdb0bd48f0264b6eada0060d1c7ed52da3eb69c989', 'not the one-page wizard pack before the Toll Crown boss rush');
  assert.notEqual(digest(pack), '658e960f31855951dd3aa6c410ca75bca3e0b15c101d5b08093dc2f8745c8bcc', 'not the CHEATS pack before the one-page wizard');
  assert.notEqual(digest(pack), '699449236cb6a4be8e571c434cab153a7daf2453969efb0210ce50229b6b9377', 'not the show-don\'t-tell pack before every boss got its own machine and CHEATS');
  assert.notEqual(digest(pack), '09e544afeeaaec861868f993df12b42cc14eb443cbb52459a81b415b2c85a908', 'not the closed-tab resume pack before show-don\'t-tell');
  assert.notEqual(digest(pack), '59ae1b2ed05ea418d69784cd2e94370b2a27ec792d733c31ae8ae70431efddb0', 'not the garage wizard pack before the closed-tab resume fix');
  assert.notEqual(digest(pack), '32f919f1b0720d16a7e6d6afae200dcce056063af6b44741b0b684e5586fa55b', 'not the round 4 pack before the garage wizard');
  assert.notEqual(digest(pack), '40223b3f2b662c43572951bf716cf6023b76339455a4c7b6dc24374e9643eba9', 'not the four-highway rebalance pack');
  assert.notEqual(digest(pack), '86af92d9a4255b623d9f920557276e7c84912efdac8014b42db12b7a04f4f990', 'not the pre-rebalance four-highway pack');
  assert.notEqual(digest(pack), 'c0cb434203f4cb050100edbfd65cb9314071f8d81a65b83b96e4cd4b0aae179c', 'not the previous three-highway pack');
  assert.notEqual(digest(pack), 'd910fddd46371a6afa111b2c4f938a3503273a2999edfe17fa856ce989b5911a', 'not the previous faster-cruise pack');
  assert.notEqual(digest(pack), '905e59766ba40f50fd3cfc9f7435ff8756fb5a1eb92837b0744c760831823ead', 'not the obsolete keyboard-only pack');
  const receipt = read(`${playDir}/export-receipt.md`);
  assert.ok(receipt.includes(sourceCommit), 'pinned source provenance');
  assert.ok(receipt.includes(overdrivePackHash), 'receipt identifies this artifact');
  const entries = readPack(pack);
  assert.ok(entries.includes('project.binary'));
  assert.ok(entries.includes('main.tscn.remap'));
  assert.ok(entries.some(name => name.startsWith('scripts/core/ride.')));
  assert.ok(entries.some(name => name.startsWith('scripts/core/control_state.')), 'input ownership shipped');
  assert.ok(entries.some(name => name.startsWith('scripts/presentation/touch_controls.')), 'phone controls shipped');
  for (const script of ['partner', 'lockon', 'tally', 'lock_ring', 'gates', 'boss_cannons', 'raider', 'pod', 'campaign', 'fork']) {
    assert.ok(entries.includes(`scripts/core/${script}.gdc`), `runtime script: ${script}`);
  }
  assert.ok(entries.includes('scripts/presentation/carrier_view.gdc'), 'Keelshadow Run carrier shipped');
  for (const script of ['arcade', 'checkpoint', 'story', 'backup', 'drums', 'gauntlet', 'final_boss', 'offer']) {
    assert.ok(entries.includes(`scripts/core/${script}.gdc`), `round 4 runtime script: ${script}`);
  }
  for (const name of entries) {
    assert.ok(!/(^|\/)(addons|tests|e2e|reports|build)\//.test(name), `unexpected shipped resource: ${name}`);
  }
});

test('Pixel Fill stages the verified pack on the unchanged shared engine', () => {
  // Runtime files match games/pixel-fill/game at hooray_racing commit
  // 65d528d2c1dda5347472dd00e288bfdbfabab297, exported with Godot 4.7.2.
  const directory = 'public/play/pixel-fill';
  const html = read(`${directory}/index.html`);
  const config = JSON.parse(html.match(/new Engine\((\{[^\n]*\})\);/)[1]);
  assert.equal(config.executable, '/play/engine/godot');
  assert.equal(config.mainPack, 'index.pck');
  assert.deepEqual(config.gdextensionLibs, []);
  assert.ok(html.includes('<script src="/play/engine/godot.js"></script>'));
  assert.ok(!html.includes('<script src="index.js"></script>'));
  assert.ok(html.includes('touch-action:none'), 'touch-first shell retained');
  // Upstream's unchanged shell metadata lags the fourteen-picture runtime catalog.
  assert.match(html, /Eleven detailed pictures and certified random puzzles/);
  assert.match(html, /name="theme-color" content="#101012"/);
  const pack = fs.readFileSync(`${directory}/index.pck`);
  assert.equal(digest(pack), '54c68e808afcf93f2f7c1b85a0f4a8028e93a524fd350f6f92c781829b1b4591');
  assert.notEqual(digest(pack), '9d88bba5103746db881604ec9850da5950a064e4e041dc05c5586c931cbb46aa', 'not the previous uncached rendering build');
  assert.notEqual(digest(pack), '0e24d8ee8da429fa87b3d005c04c82876309494409a10e5421294630bbfa9ecb', 'not the previous eleven-picture build');
  assert.notEqual(digest(pack), '534f697fc21e1436ce37dad69d31895d9c9b93e0e906e3df9fbd1a4a638641cb', 'not the previous ten-picture build');
  assert.notEqual(digest(pack), '1d000dd9809c81de713ee4337d5bac62ef8f3d2ed8ce558d2207fe314f1a75c3', 'not the obsolete equal-tile pack');
  assert.notEqual(digest(pack), 'e708f36a49352f4bf81fc47188bf6a66ed44b461e737db8ff5a0164ec4632049', 'not the obsolete maze/tapping pack');
  const receipt = read(`${directory}/export-receipt.md`);
  assert.ok(receipt.includes('65d528d2c1dda5347472dd00e288bfdbfabab297'), 'pinned source provenance');
  assert.ok(receipt.includes(digest(pack)), 'receipt identifies this rebuilt artifact');
  assert.match(html, /Slide differently shaped containers through empty space/);
  assert.match(html, /Matching sand drains only where a container touches the picture/);
  assert.match(html, /Grains fall and settle; wrong colors block the mouth/);
  assert.match(html, /Full containers pop and free their whole footprint/);
  assert.match(html, /In landscape, gravity points right/);
  assert.equal(config.fileSizes['index.pck'], pack.length);
  assert.equal(config.fileSizes['/play/engine/godot.wasm'], fs.statSync('public/play/engine/godot.wasm').size);
  const entries = readPack(pack);
  assert.ok(entries.includes('project.binary'));
  assert.ok(entries.includes('main.tscn.remap'));
  assert.ok(!entries.some(name => name.startsWith('scripts/maze.')), 'obsolete maze generator is not shipped');
  for (const script of ['catalog', 'layout', 'main', 'puzzle', 'solution']) {
    assert.ok(entries.includes(`scripts/${script}.gdc`), `runtime script: ${script}`);
  }
  for (const name of entries) {
    assert.ok(!/(^|\/)(addons|tests|e2e|reports|build)\//.test(name), `unexpected shipped resource: ${name}`);
  }
  for (const [extension, hash] of Object.entries(engineHashes)) {
    assert.equal(digest(fs.readFileSync(`public/play/engine/godot${extension}`)), hash);
    assert.equal(fs.existsSync(`${directory}/index${extension}`), false, 'no duplicate engine');
  }
  assert.equal(digest(fs.readFileSync('dist/play/pixel-fill/index.pck')), digest(pack));
  assert.equal(read('dist/play/pixel-fill/index.html'), html);
});

test('Pixel Fill is discoverable with accurate controls and lazy detail-page play', () => {
  const game = games.find(game => game.slug === 'pixel-fill');
  assert.ok(game);
  assert.equal(game.name, 'Hooray! Pixel Fill');
  assert.equal(game.orientation, 'portrait');
  assert.equal(game.background, '#101012');
  assert.equal(playUrl(game), '/play/pixel-fill/');
  assert.match(game.description, /fourteen detailed pictures and four difficulties/i);
  assert.match(game.description, /random mode choose a picture and generate its board/i);
  assert.match(game.touch.join(' '), /randomly chosen picture and board/i);
  assert.doesNotMatch(game.description, /randomly generated picture/i);
  assert.match(game.goal, /[Ee]mpty the picture/);
  assert.match(game.description, /horizontal, vertical and large square containers/);
  assert.match(game.goal, /automatically collect matching sand/);
  assert.match(game.goal, /[Ww]rong colors block the mouth/);
  assert.match(game.goal, /pops at 100%/);
  for (const control of [/drag/i, /adjacent empty spaces/i, /whole shape/i, /sand falls and settles/i, /gravity points right/i, /Restart/, /Menu/]) {
    assert.match(game.touch.join(' '), control);
  }
  for (const control of [/click and drag/i, /whole shape/i, /sand falls and settles/i, /gravity points right/i, /Escape/, /not the keyboard/i]) {
    assert.match(game.keyboard.join(' '), control);
  }

  const listing = read('dist/games/index.html');
  for (const entry of games) {
    assert.ok(listing.includes(`href="/games/${entry.slug}"`), `listed: ${entry.slug}`);
    assert.ok(fs.existsSync(`dist/games/${entry.slug}/index.html`), `detail route: ${entry.slug}`);
  }
  assert.ok(listing.includes(`src="${game.image}"`));
  assert.ok(listing.includes(game.imageAlt));
  const cover = read(`public${game.image}`);
  assert.match(cover, /<svg[^>]+viewBox="0 0 800 450"/);
  assert.match(cover, /[Cc]over illustration/);
  assert.equal(read(`dist${game.image}`), cover, 'cover ships with the catalog');

  const detail = read('dist/games/pixel-fill/index.html');
  assert.ok(detail.includes(game.name));
  assert.match(detail, /class="[^"]*portrait/);
  assert.ok(detail.includes('data-src="/play/pixel-fill/"'));
  assert.ok(!detail.includes(' src="/play/pixel-fill/"'), 'no engine download before Play');
  assert.ok(detail.includes('href="/play/pixel-fill/"'), 'full-screen play link');
  assert.ok(detail.includes('data-play'));
  assert.ok(detail.includes('data-kind="touch"'));
  assert.ok(detail.includes('data-kind="keyboard"'));
  assert.match(detail, /Matching sand falls and settles into the container automatically/i);
  assert.match(detail, /whole shape must fit/);
  assert.match(detail, /gravity points right/);
  assert.match(detail, /pop at 100%/);
  assert.doesNotMatch(detail, /maze passages|walls block|top arrow|tap.*repeatedly|click.*repeatedly/i);
  assert.match(detail, /not the keyboard/i);
  assert.ok(!detail.includes('id="how-it-was-made"'), 'no invented prompt history');
  assert.ok(!detail.includes('href="#how-it-was-made"'), 'no dead prompt-history link');
  assert.ok(detail.includes('href="/blog/hooray-harness-godot/"'), 'general harness article stays available');
  assert.ok(fs.existsSync('dist/play/pixel-fill/index.html'), 'play link has a shipped target');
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
  assert.match(detail, /left.*right.*pad/i);
  assert.match(detail, /hold.*fire/i);
  assert.doesNotMatch(detail, /keyboard required|no touch riding controls/i);
  assert.ok(detail.includes('landscape'));
  assert.equal(digest(fs.readFileSync('dist/play/overdrive/index.pck')), digest(fs.readFileSync(`${playDir}/index.pck`)));
  const png = fs.readFileSync('public/assets/images/games/overdrive.png');
  assert.equal(png.subarray(0, 8).toString('hex'), '89504e470d0a1a0a');
  assert.ok(png.readUInt32BE(16) >= 320 && png.readUInt32BE(20) >= 200, 'real screenshot dimensions');
  assert.equal(digest(fs.readFileSync('dist/assets/images/games/overdrive.png')), digest(png));
});

test('Hooray Racing ships the pinned nine-track export on the unchanged shared engine', () => {
  const directory = 'public/play/hooray-racing';
  const html = read(`${directory}/index.html`);
  const config = JSON.parse(html.match(/const GODOT_CONFIG = (\{[^\n]*\});/)[1]);
  const pack = fs.readFileSync(`${directory}/index.pck`);
  const hash = '89c2a769503e2c34b15cf1a2f6dd0ee4b21a4e2400d7e1c8dfb2d0a23125905a';
  assert.equal(digest(pack), hash);
  assert.equal(config.executable, '/play/engine/godot');
  assert.equal(config.mainPack, 'index.pck');
  assert.equal(config.fileSizes['index.pck'], pack.length);
  assert.equal(config.fileSizes['/play/engine/godot.wasm'], fs.statSync('public/play/engine/godot.wasm').size);
  assert.deepEqual(config.gdextensionLibs, []);
  assert.ok(html.includes('<script src="/play/engine/godot.js"></script>'));
  assert.ok(html.includes('const GODOT_THREADS_ENABLED = false;'));
  for (const [extension, engineHash] of Object.entries(engineHashes)) {
    assert.equal(digest(fs.readFileSync(`public/play/engine/godot${extension}`)), engineHash);
    assert.equal(fs.existsSync(`${directory}/index${extension}`), false, 'no duplicate engine');
  }
  const entries = readPack(pack);
  for (const resource of [
    'project.binary', 'main.tscn.remap', 'scripts/main.gdc',
    'scripts/world/track_data.gdc', 'scripts/world/racer_stats.gdc',
    'scripts/tracks/elevator_pitch.gdc', 'scripts/tracks/inbox_zero_falls.gdc',
    'scripts/tracks/quarterly_peaks.gdc', 'scripts/tracks/data_lake.gdc',
    'scripts/tracks/moonshot_base.gdc', 'scripts/hazards/meteor_storm.gdc',
    'scripts/presentation/track/glide_guide.gdc',
    'scripts/presentation/track/obstacle_models.gdc',
  ]) {
    assert.ok(entries.includes(resource), `shipped runtime resource: ${resource}`);
  }
  for (const name of entries) {
    assert.ok(!/(^|\/)(addons|tests|e2e|reports|build)\//.test(name), `unexpected shipped resource: ${name}`);
  }
  const receipt = read(`${directory}/export-receipt.md`);
  assert.ok(receipt.includes('9f9d9642c2451f120f9bb2267a0c10c90def4d16'));
  assert.ok(receipt.includes(hash));
  assert.equal(digest(fs.readFileSync('dist/play/hooray-racing/index.pck')), hash);
  assert.equal(read('dist/play/hooray-racing/index.html'), html);
});

test('Hooray Racing remains discoverable with instructions-first landscape play', () => {
  const game = games.find(game => game.slug === 'hooray-racing');
  assert.equal(game.orientation, 'landscape');
  assert.equal(playUrl(game), '/play/hooray-racing/');
  assert.equal(game.tagline, 'Nine tracks. One team.');
  assert.ok(game.description.length <= 360, `catchy description, got ${game.description.length} chars`);
  assert.match(game.description, /six racers/i);
  assert.match(game.description, /nine circuits/i);
  assert.match(game.description, /two laps/i);
  for (const track of ['Inbox Zero Falls', 'Quarterly Peaks', 'Data Lake Archipelago', 'Moonshot Base']) {
    assert.match(game.description, new RegExp(track));
  }
  assert.match(game.touch.join(' '), /BRAKE.*drift/);
  // A short hook and a controls diagram, like Overdrive (owner, 2026-12-16).
  assert.ok(game.goal.length <= 100, `the hook is short, got ${game.goal.length} chars`);
  for (const fact of [/Two laps/, /Five rival karts/, /[Dd]rift/, /glide/, /cross the line first/]) {
    assert.match(game.goal, fact);
  }
  assert.equal(game.controlsDiagram?.src, '/assets/images/games/hooray-racing-controls.svg');
  const racingDiagram = read(`public${game.controlsDiagram.src}`);
  for (const label of ['LEFT', 'RIGHT', 'ITEM', 'BRAKE', 'GAS', 'DRIFT']) {
    assert.ok(racingDiagram.includes(label), `diagram labels ${label}`);
  }
  assert.match(game.controlsDiagram.alt, /LEFT and RIGHT.*ITEM.*BRAKE.*GAS.*drift/);
  assert.equal((read('dist/games/hooray-racing/index.html').match(/data-controls-diagram/g) ?? []).length, 1);
  assert.deepEqual(game.keys.map(entry => entry.label), ['gas', 'brake', 'steer', 'drift', 'item']);
  assert.match(game.keyboard.join(' '), /hold S.*drift/);
  const listing = read('dist/games/index.html');
  assert.ok(listing.includes('href="/games/hooray-racing"'));
  assert.ok(listing.includes(`src="${game.image}"`));
  assert.ok(listing.includes(game.imageAlt));
  assert.ok(fs.statSync(`public${game.image}`).size > 0);
  const detail = read('dist/games/hooray-racing/index.html');
  assert.ok(detail.includes('data-src="/play/hooray-racing/"'));
  assert.ok(!detail.includes(' src="/play/hooray-racing/"'), 'no engine download before Play');
  assert.ok(detail.includes('href="/play/hooray-racing/"'));
  assert.match(detail, /class="[^"]*game-frame[^\"]*landscape/);
  for (const attribute of ['data-play', 'data-kind="touch"', 'data-kind="keyboard"']) {
    assert.ok(detail.includes(attribute), attribute);
  }
  assert.ok(detail.includes('Inbox Zero Falls'));
});

test('playing any game hides the header and page and gives the game the whole window', () => {
  for (const game of games) {
    const detail = read(`dist/games/${game.slug}/index.html`);
    const links = [...detail.matchAll(/href="(\/_astro\/[^"]+\.css)"/g)].map(match => read(`dist${match[1]}`));
    const inline = [...detail.matchAll(/<style[^>]*>([^<]*)<\/style>/g)].map(match => match[1]);
    const css = [...links, ...inline].join('\n');
    const playing = [...css.matchAll(/([^{}]*html\.playing[^{}]*)\{([^}]*)\}/g)].map(([, selector, body]) => ({ selector, body }));
    const rule = (selector, body) => assert.ok(playing.some(entry => selector.test(entry.selector) && body.test(entry.body)), `${game.slug}: ${selector}`);
    rule(/html\.playing body\s*>\s*header/, /display:\s*none/);
    rule(/html\.playing [^,>]*\[data-intro\]/, /display:\s*none/);
    rule(/html\.playing [^,>]*\[data-stage\]/, /position:\s*fixed/);
    rule(/html\.playing \.game-frame/, /height:\s*100%/);
    assert.match(detail, /<body[^>]*>\s*<header/, `${game.slug}: the header is where the rule finds it`);
    assert.match(detail, /data-stage[^>]*>[\s\S]*?<iframe/, `${game.slug}: the game is on the stage`);
  }
});

test('the separate browser acceptance entry point is parseable and requires an explicit release hash', () => {
  const manifest = JSON.parse(read('package.json'));
  assert.equal(manifest.scripts['test:browser'], 'node scripts/pixel-fill-browser.mjs');
  assert.match(manifest.devDependencies['playwright-core'], /^\d+\.\d+\.\d+$/);
  execFileSync(process.execPath, ['--check', 'scripts/pixel-fill-browser.mjs']);
  // This preflight exits before building/launching: no browser journey runs in focused tests.
  assert.throws(() => execFileSync(process.execPath, ['scripts/pixel-fill-browser.mjs'], {
    stdio: 'pipe', timeout: 10_000,
  }), error => {
    assert.match(String(error.stderr), /supply the intended release pack SHA-256/);
    return true;
  });
});

test('Pocket Hole stages the verified pack on the unchanged shared engine', () => {
  // Exported from games/pocket-hole at hooray_games commit
  // 4bb186d08bf2a21ea61ea6f76be90212b4eb975b (PR #126, Pocket Hole v2.2) with Godot 4.7.2; the receipt records how.
  const directory = 'public/play/pocket-hole';
  const html = read(`${directory}/index.html`);
  const config = JSON.parse(html.match(/const GODOT_CONFIG = (\{[^\n]*\});/)[1]);
  assert.equal(config.executable, '/play/engine/godot');
  assert.equal(config.mainPack, 'index.pck');
  assert.deepEqual(config.gdextensionLibs, []);
  assert.ok(html.includes('<script src="/play/engine/godot.js"></script>'));
  assert.ok(html.includes('touch-action:none'), 'touch-first shell retained');
  const pack = fs.readFileSync(`${directory}/index.pck`);
  assert.equal(digest(pack), 'c13f055b61072d0bc862672f5b85fac23007acd1b71a3e165a74060a36b74286');
  assert.equal(config.fileSizes['index.pck'], pack.length);
  assert.equal(config.fileSizes['/play/engine/godot.wasm'], fs.statSync('public/play/engine/godot.wasm').size);
  const receipt = read(`${directory}/export-receipt.md`);
  assert.ok(receipt.includes('4bb186d08bf2a21ea61ea6f76be90212b4eb975b'), 'pinned source provenance');
  assert.ok(receipt.includes(digest(pack)), 'receipt identifies this artifact');
  const entries = readPack(pack);
  assert.ok(entries.includes('project.binary'));
  assert.ok(entries.includes('main.tscn.remap'));
  for (const script of ['main', 'pocket_layout', 'score', 'drag_input', 'art/models', 'art/shapes']) {
    assert.ok(entries.includes(`scripts/${script}.gdc`), `runtime script: ${script}`);
  }
  for (const name of entries) {
    assert.ok(!/(^|\/)(addons|tests|e2e|reports|build)\//.test(name), `unexpected shipped resource: ${name}`);
  }
  const game = games.find(entry => entry.slug === 'pocket-hole');
  assert.equal(playUrl(game), '/play/pocket-hole/');
  assert.ok(fs.existsSync(`public${game.image}`), 'cover image exists');
  assert.ok(game.description.length <= 360, `catchy description, got ${game.description.length} chars`);
});

test('Night Heron stages the tested pack on the unchanged shared engine, with simple touch controls', () => {
  // Exported from games/nightheron/game at hooray_games commit
  // 517aab57c7178c10f9ed162b8bb396806e701bd5 (pull requests #249 to #258) with Godot 4.7.2; the receipt records how.
  const directory = 'public/play/night-heron';
  const html = read(`${directory}/index.html`);
  const config = JSON.parse(html.match(/const GODOT_CONFIG = (\{[^\n]*\});/)[1]);
  assert.equal(config.executable, '/play/engine/godot');
  assert.equal(config.mainPack, 'index.pck');
  assert.deepEqual(config.gdextensionLibs, []);
  assert.ok(html.includes('<script src="/play/engine/godot.js"></script>'));
  assert.ok(html.includes('const GODOT_THREADS_ENABLED = false;'), 'single-threaded export shell');
  assert.ok(html.includes('viewport-fit=cover'), 'the game page draws to the edges of a phone');
  const pack = fs.readFileSync(`${directory}/index.pck`);
  assert.equal(digest(pack), 'ab65bc30874d497d2c4feecf531270e45057479632a450a20678c031fe518c57');
  assert.equal(config.fileSizes['index.pck'], pack.length);
  assert.equal(config.fileSizes['/play/engine/godot.wasm'], fs.statSync('public/play/engine/godot.wasm').size);
  for (const ext of ['.js', '.wasm', '.audio.worklet.js', '.audio.position.worklet.js']) {
    assert.equal(fs.existsSync(`${directory}/index${ext}`), false, 'no duplicate engine');
  }
  const receipt = read(`${directory}/export-receipt.md`);
  assert.ok(receipt.includes('517aab57c7178c10f9ed162b8bb396806e701bd5'), 'pinned source provenance');
  assert.ok(receipt.includes(digest(pack)), 'receipt identifies this artifact');
  assert.match(receipt, /Not tested:\*\* a real phone, Safari/, 'the receipt says what nobody has tried');
  for (const notice of ['Phantom Camera 0.12.1.1', 'Beehave 2.9.3']) assert.ok(receipt.includes(`### ${notice}`), `licence notice: ${notice}`);
  const entries = readPack(pack);
  assert.ok(entries.includes('project.binary'));
  assert.ok(entries.includes('scenes/main.tscn.remap'));
  for (const script of ['core/touch/touch_layout', 'core/touch/floating_stick', 'core/moves/move_book', 'core/ninpo/ninpo_book', 'core/touch/pause_layout', 'core/pickups/drop_dice', 'presentation/ui/touch_controls', 'presentation/ui/pause_menu', 'presentation/web/web_look']) {
    assert.ok(entries.includes(`scripts/${script}.gdc`), `runtime script: ${script}`);
  }
  // The browser build ships the lighter models only.
  for (const model of ['heron/heron', 'dummy/dummy', 'weapons/plume', 'weapons/longreed', 'weapons/greatbill', 'weapons/star']) {
    assert.ok(entries.includes(`assets/models/web/${model}.glb.import`), `web model: ${model}`);
  }
  for (const name of entries) {
    // Two add-ons ship, with their licences in the receipt; the test add-on and any other do not.
    if (name.startsWith('addons/')) assert.match(name, /^addons\/(beehave|phantom_camera)\//, `unexpected add-on: ${name}`);
    assert.ok(!/(^|\/)(tests|e2e|reports|build|tools|reference)\//.test(name), `unexpected shipped resource: ${name}`);
    // (surfaces_import.gd is the small script that gives the web models their texture maps.)
    assert.ok(!/^assets\/models\/(?!web\/|surfaces_import\.gd)/.test(name), `a full-size model is in the pack: ${name}`);
    assert.ok(!/^assets\/textures\/level\/(?!web\/)/.test(name), `a full-size texture is in the pack: ${name}`);
  }
  const game = games.find(entry => entry.slug === 'night-heron');
  assert.equal(game.name, 'Night Heron');
  assert.equal(playUrl(game), '/play/night-heron/');
  assert.equal(game.orientation, 'landscape');
  assert.equal(game.edgeToEdge, true);
  assert.ok(fs.existsSync(`public${game.image}`), 'cover image exists');
  for (const file of ['icon-512.png', 'icon-192.png', 'icon-maskable-512.png', 'apple-touch-icon.png', 'favicon-32.png']) {
    assert.ok(fs.statSync(`public${game.icon}/${file}`).size > 0, `icon: ${file}`);
  }
  assert.ok(game.description.length <= 125, `a two-line hook, got ${game.description.length} chars`);
  assert.doesNotMatch(game.description, /this build|new in/i);
  assert.ok(game.touch.length <= 4 && game.keyboard.length <= 4, 'short control lists');
  // Owner, 2026-12-30, after playing the first build: "we need separate buttons for heavy attack
  // and quck attack. Block should be a button. Block and a direction makes you roll".
  for (const ring of ['Quick', 'Heavy', 'Jump', 'Block', 'Star', 'Ninpo']) {
    assert.ok(game.touch[0].includes(ring), `the page names the ${ring} ring`);
  }
  for (const lines of [game.touch, game.keyboard]) {
    assert.match(lines.join(' '), /hold (block|e)\b.*roll/i, 'block is held, and rolls');
    assert.doesNotMatch(lines.join(' '), /by himself/i, 'he no longer blocks by himself');
  }
  // Owner, 2026-12-31: the weapon and the ninpo are chosen on the pause screen, the controls are a page of it.
  assert.match(game.touch.join(' '), /pause to pick your weapon and ninpo/i);
  const page = read('dist/games/night-heron/index.html');
  assert.ok(page.includes('data-src="/play/night-heron/"'), 'the game loads only when Play is pressed');
  assert.ok(page.includes('viewport-fit=cover'));
  assert.ok(page.includes(`${game.icon}/apple-touch-icon.png`));
  assert.ok(read('dist/games/index.html').includes('href="/games/night-heron"'), 'listed on /games/');
  // No post about this one yet, so its page has no "How HoorayHarness built it" link.
  assert.equal(game.post, null);
  assert.doesNotMatch(page, /HoorayHarness/);
  assert.match(read('dist/games/pocket-hole/index.html'), /How HoorayHarness built it/, 'the other games keep their link');
});
