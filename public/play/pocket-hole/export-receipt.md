# Pocket Hole web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `4bb186d08bf2a21ea61ea6f76be90212b4eb975b`, `main` of hooray_games (the merge of PR #126, hooray-r-npe, Pocket Hole v2.2). The pack was exported and tested at the PR head `f814f4df6d5e23d6632c7e6be1b7f9b02073a67f`; `games/pocket-hole` is identical in both commits.
  - Replaces the v2.1 pack (`5135f0b`): the edge arrow shows only when nothing that fits is in view or under 5% is left; a larger size-up burst with rays; a clearer win screen; formations no longer overlap. Still 810 objects a level, six levels, four sizes; no timer, enemies or saved data.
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

- Pack: `index.pck`, **43,548 bytes**.
- SHA-256: `c13f055b61072d0bc862672f5b85fac23007acd1b71a3e165a74060a36b74286`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/pocket-hole/`.
- Icons and splash are Godot's defaults, byte-identical to the other Godot games here.
- The catalogue cover, `/assets/images/games/pocket-hole.png`, is the web gallery's `size-up` capture from this pack.

## Verification and scope

- **Godot import, script check and Web release export:** import exited 0; 11 scripts checked, 0 failed; the Web export exited 0.
- **Game unit and integration suites:** GdUnit4 under Xvfb: **33 test cases, 0 failures, 0 errors**.
- **Smoke:** the main scene printed HOORAY_READY.
- **Game web journey:** the game's own Playwright suite ran against this exact pack (`GAME_BUILD` = the SHA-256 above) in Chromium with the GPU flags (`HOORAY_GPU=1`): **3/3** on five consecutive runs, 48–56 s each (boot and render of the 810-object field; real input through a full win, next level and restart; phone touch, pause, resize and focus at DPR 3 inside a player-page iframe). Frame time of the dense start field on the GPU gate: median 16.7 ms, p95 16.7 ms over 179 frames.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** Safari/iPhone rendering, thumb comfort and frame rate on a physical phone.
