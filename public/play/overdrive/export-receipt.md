# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `f41ef6134fb90d1c182a04f81869603b2deba311`, the tip of branch `overdrive/hooray-r-us2.9`. It contains hooray_racing PRs #75–#78, which are all merged. `games/overdrive` at this commit is identical to `main` at `363c88259edc0273b09ada99d3ea9e2221f2b101`; since then `main` has changed only other games.
  - Three highways (Cinder Pass, Lumen Viaduct, Tempest Span), each ending in a three-phase boss.
  - The 45 m/s ride, with 67.5 m/s OVERDRIVE.
  - An AI partner rider with distress calls and rescues.
  - Hit count, multi-kill bonus and stage medals; the lock-on salvo; closing lock rings and cut-offs.
  - Repair gate chains (#75), destructible boss cannons (#76), Raiders from behind with DODGE shoulder checks (#77), and stolen gun pods with the ARC weapon (#78).
  - Still silent: the game has no audio.
- Project: `games/overdrive/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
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

Before staging, compare `index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` with their `public/play/engine/godot.*` counterparts. All four had the pinned shared-engine SHA-256s for this export, so the shared engine is unchanged. Then stage the export:

```sh
node scripts/add-godot-game.mjs <export-directory> overdrive
```

The staging script rewrites only the engine and pack URLs and their byte sizes in the upstream HTML shell, and copies the pack and icons.

## Artifact

- Pack: `index.pck`, **139,056 bytes** (previously 71,256).
- SHA-256: `c0cb434203f4cb050100edbfd65cb9314071f8d81a65b83b96e4cd4b0aae179c`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is the game's own `partner-landscape` web-journey capture of this build (Lumen Viaduct, 2868×1320), scaled to 1000×460.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files matched the site's pinned shared-engine SHA-256s.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) against this export in Chromium passed **3/3** in 1.4 min. It covers the garage and loadout, phone touch controls, rotation, resize and focus loss, and a banked campaign through both later highways and their bosses.
- **Website:** `npm test` (`node --test scripts/overdrive.test.mjs`, which rebuilds the site first) passed **10/10** on a fresh `npm ci`. `npm run build` built 18 pages.
- **Built site in a browser:** `dist/` served with `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`. In Chromium at 956×440 and at 440×956 (device scale 1, touch), `/play/overdrive/` booted to the Cinder Pass garage, `#overdrive-status` reported `Ride: garage.` and `Save: OK`, and the console showed no errors.
- **Not run here:** the GdUnit4 unit and integration suites.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
