# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `b942c32edfd1c94ade4967da09e0f84513e086ae`, the tip of branch `overdrive/hooray-r-us2.11`.
  - It contains hooray-r-us2.10, the campaign graph refactor: stages become data, with no behaviour change (hooray_racing PR #79, merged).
  - It contains hooray-r-us2.11, the new Keelshadow Run stage and the forked road after Cinder Pass (PR #80, merged as `8c3d67c`). `games/overdrive` at this commit is identical to `main` at `8c3d67cf4a9712fd8d63b1210a418771a494eaea`.
  - It builds on the previous export (`f41ef61`, PRs #75–#78).
  - It does **not** include hooray-r-us2.26, the enemy and boss HP rebalance, which is still in progress. Enemy and boss hull are as before; Keel Battery has 840 hull, like Prism Hauler.
  - Four highways: Cinder Pass, then a five-second fork where the bike's side of the road picks Lumen Viaduct (left or centre) or Keelshadow Run (right), then Tempest Span. Clearing Cinder Pass unlocks both tier-1 roads in the garage.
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

- Pack: `index.pck`, **153,876 bytes** (previously 139,056).
- SHA-256: `86af92d9a4255b623d9f920557276e7c84912efdac8014b42db12b7a04f4f990`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is the game's own `route-keelshadow-run` web-journey capture of this build, unmodified at 800×600. It shows Keelshadow Run with the carrier hull, a dropped crate and the partner rider.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files matched the site's pinned shared-engine SHA-256s. Icons and splash are byte-identical to the previous export.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) against this export in Chromium passed **3/3** in 1.5 min. It covers the garage and loadout, phone touch controls, rotation, resize and focus loss, a banked campaign through the later highways and their bosses, and the `route-keelshadow-run` ride.
- **Website:** `npm test` (`node --test scripts/overdrive.test.mjs`, which rebuilds the site first) passed **10/10** on a fresh `npm ci`. `npm run build` built 18 pages.
- **Built site in a browser:** `dist/` served with `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`. In Chromium at 956×440 and at 440×956 (device scale 1, touch), `/play/overdrive/` booted to the Cinder Pass garage, `#overdrive-status` reported `Ride: garage.` and `Save: OK`, and the console showed no errors.
- **Not run here:** the GdUnit4 unit and integration suites.
- **Not in this build:** hooray-r-us2.26, the enemy and boss HP rebalance, which is still in progress.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
