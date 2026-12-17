# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `897074c5914782d1e7ff7fce398cc95a122aa0c1`, the tip of branch `overdrive/hooray-r-zj2.11` (hooray-r-zj2.11, STORY MODE, ARCADE MODE and STAGE SELECT).
  - **This build is from unmerged work.** The commit is hooray_racing PR #101, stacked on PR #100 and PR #99, which is stacked on `main` at `9fb247f400f093cb609cfa205f34c210479a2e63` (the merge of PR #98). All three PRs were open, not merged, when this export was made; `games/overdrive` here is `main` plus those three PRs' commits and nothing else:
    - `c4153c4`, hooray-r-zj2.9 (PR #99): round 8, Toll Crown, with every road's hazard in turn, the Grand Toll final boss in two forms, the Tollmaster's offer and two endings.
    - `eca9bdc`, hooray-r-zj2.10 (PR #100): session checkpoints and RESUME RUN, so a reload no longer throws a ride away (sessionStorage: it survives a reload, not a closed tab).
    - `897074c`, hooray-r-zj2.11 (PR #101): STORY MODE and ARCADE MODE in the garage, the eight rounds in a fixed order with no level menu until Round 8 is beaten, then STAGE SELECT.
  - From `main` it carries everything merged since the previous export (`f45b87d`, us2.26, PR #81), PRs #82–#98: the secret Colossus Causeway (us2.12), the bonus run (us2.13), the bike's form (us2.14), CONTINUE? and the initials table (us2.15), expert mode (us2.16), the attract demo (us2.17), health and shield bars with ground pickups and no boss safe lane (us2.27), the deeper garage (us2.28), the plain-words HUD (us2.29), the model kit (zj2.1), the eight-round frame and story (zj2.2), the backup strike (zj2.3), supply drums (zj2.4) and rounds 4–7: Neon Row (zj2.5), Drydock Mile (zj2.6), Slagworks (zj2.7) and Spire Ramp (zj2.8).
  - Eight rounds in a fixed order: Cinder Pass; then a five-second fork to Lumen Viaduct (left or centre) or Keelshadow Run (right), or the secret Colossus Causeway for a rider who destroyed every shoulder gun on Cinder Pass; then Tempest Span, Neon Row, Drydock Mile, Slagworks, Spire Ramp (a gauntlet of three gatekeepers) and Toll Crown (the Grand Toll).
  - Still silent: the game has no audio.
- Project: `games/overdrive/game`.
- Exporter and matching templates: Godot **4.7.2.stable** (`4.7.2.stable.official.ed1daf0bf`), standard build.
- Preset: the unchanged upstream `Web` preset, as a release export:
  - `variant/thread_support=false`
  - GL Compatibility
  - no GDExtensions and no service worker
  - its `exclude_filter` keeps `addons/gdUnit4/`, `tests/`, `e2e/`, `build/` and `reports/` out of the pack.
- Source acquisition: a clean detached worktree of the pinned commit.

## Reproduction

From `games/overdrive/game` in a clean checkout of the pinned commit, with Godot 4.7.2 and matching templates:

```sh
godot --headless --path . --import
godot --headless --path . --export-release Web build/web/index.html
```

Before staging, compare `index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` with their `public/play/engine/godot.*` counterparts. All four were byte-identical to the shared engine for this export, so the shared engine is unchanged. Then stage the export:

```sh
node scripts/add-godot-game.mjs <export-directory> overdrive
```

The staging script rewrites only the engine and pack URLs and their byte sizes in the upstream HTML shell, and copies the pack and icons.

## Artifact

- Pack: `index.pck`, **374,636 bytes** (previously 155,716).
- SHA-256: `32f919f1b0720d16a7e6d6afae200dcce056063af6b44741b0b684e5586fa55b`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is the game's own `route-toll-crown` web-journey capture of this build, unmodified at 800×600. It shows Toll Crown at dawn under its stone arches, with the partner rider, a barrier, two lock rings and the plain-words HUD (HP and SHIELD bars, HITS, $, BACKUP).

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files were byte-identical to the site's shared engine. Icons and splash are byte-identical to the previous export.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) against this export (`GAME_BUILD` set to the pack SHA-256 above) in Chromium 153 on the GPU renderer (ANGLE on the NVIDIA EGL driver) passed **3/3** in 2.9 min. It covers the story premise, the garage and loadout, STORY and ARCADE mode, RESUME RUN after a reload, phone touch controls, rotation, resize and focus loss, the backup strike, a banked campaign that clears later highways and their bosses, and the `route-*` rides, Toll Crown included.
- **Website:** `npm test` (`node --test scripts/overdrive.test.mjs`, which rebuilds the site first) passed **11/11** on a fresh `npm ci`. `npm run build` built 19 pages.
- **Built site in a browser:** `dist/` served by `astro preview` (no COOP/COEP headers, as on the live host; this export is single-threaded). In Chromium (GPU, ANGLE) at 956×440 and at 440×956 (device scale 1, touch), `/play/overdrive/` booted on a fresh save to the ARCLIGHT CITY premise with `#overdrive-status` reporting `Ride: garage.`, `Round: 1.`, `Select: locked.`, `Play: story.` and `Save: OK`; skipping it and pressing Enter launched Cinder Pass with the HP and SHIELD bars, HITS, $, BACKUP 1 and BASTION OK in the strip and the touch controls drawn. The console showed no errors.
- **Not run here:** the GdUnit4 unit and integration suites.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone, and a full eight-round Story or Arcade run by hand.
