# Pocket Hole web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `0c5b70525603f233a85f1476075410a51725a582`, `main` of hooray_games (the merge of PR #123, hooray-r-2q0).
  - First publication on this site: six relaxed collection levels across a fruit garden, a snack party and a toy box; four hole sizes; 48 objects a level; no timer, enemies or saved data.
  - Silent: the game has no audio.
- Project: `games/pocket-hole`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: the project's unchanged `Web` preset, as a release export (GL Compatibility, no GDExtensions). Its `exclude_filter` keeps `addons/gdUnit4/`, `tests/`, `e2e/`, `build/` and `reports/` out of the pack.
- Source acquisition: a clean detached worktree of the pinned commit; the pack below is the exact file the game's web journeys ran against.

## Reproduction

From `games/pocket-hole` in a clean checkout of the pinned commit, with Godot 4.7.2 and matching templates:

```sh
godot --headless --path . --import
godot --headless --path . --export-release Web build/web/index.html
```

Before staging, compare `index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` with their `public/play/engine/godot.*` counterparts. All four were byte-identical to the shared engine for this export, so the shared engine is unchanged. Then stage the export:

```sh
node scripts/add-godot-game.mjs <export-directory> pocket-hole
```

## Artifact

- Pack: `index.pck`, **21,168 bytes**.
- SHA-256: `d6b4ea11ed8cec5aefb2aff8723ac8c490817a3375115f874591c485e33eddf7`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/pocket-hole/`.
- Icons and splash are Godot's defaults, byte-identical to the other Godot games here.
- The catalogue cover, `/assets/images/games/pocket-hole.png`, is the web gallery's `fruit-grown` capture from this pack.

## Verification and scope

- **Godot import, script check and Web release export:** import exited 0; 7 scripts checked, 0 failed; the Web export exited 0.
- **Game unit and integration suites:** GdUnit4 under Xvfb: **14 test cases, 0 failures, 0 errors** (4 suites).
- **Smoke:** the main scene printed HOORAY_READY.
- **Game web journey:** the game's own Playwright suite ran against this exact pack (`GAME_BUILD` = the SHA-256 above) in Chromium with the GPU flags (`HOORAY_GPU=1`): **3/3** in 28 s (boot and render; real input through wins and replay; phone touch, pause, resize and focus).
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** Safari/iPhone rendering, thumb comfort and frame rate on a physical phone.
