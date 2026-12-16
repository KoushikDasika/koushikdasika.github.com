# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `f45b87d7f1fe26d00311ecab768c6baf929a1074`, hooray-r-us2.26. It was merged as hooray_racing PR #81 (`e4039c2`), and `games/overdrive` at this commit is identical to `main` at `e4039c2d544af9f2f4e559e123ce0d0d2650be28`.
  - It **includes the HP rebalance** (us2.26):
    - Drones have 150 hull (was 18), so the default gun takes about 2.4 s to kill one instead of 0.3 s. Flyers have 110, shoulder guns 120, elites double.
    - Bosses have about ten times the hull, plus boss armour: a fight lasts about two minutes (123–128 s for the README's competent rider, about 80 s for the strongest build).
    - Any elite you destroy drops a gun pod, not only a cut-off.
    - Gold medals moved to 220% of the single-kill basis, so they need combos.
    - Seekers, ARC and the partner gun hit harder, and the boss's hull pays up to 240 credits.
  - It also contains us2.10, the campaign graph refactor (PR #79), and us2.11, Keelshadow Run and the forked road (PR #80), which are all merged. It builds on the earlier exports (`f41ef61`, PRs #75–#78; `b942c32`, us2.11).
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

- Pack: `index.pck`, **155,716 bytes** (previously 153,876).
- SHA-256: `40223b3f2b662c43572951bf716cf6023b76339455a4c7b6dc24374e9643eba9`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is the game's own `route-keelshadow-run` web-journey capture of this build, unmodified at 800×600. It shows Keelshadow Run with the carrier hull, a dropped crate and the partner rider.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files matched the site's pinned shared-engine SHA-256s. Icons and splash are byte-identical to the previous export.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) against this export in Chromium passed **3/3** in 2.0 min. It covers the garage and loadout, phone touch controls, rotation, resize and focus loss, a banked campaign that clears the later highways and their two-minute bosses, and the `route-keelshadow-run` ride.
- **Website:** `npm test` (`node --test scripts/overdrive.test.mjs`, which rebuilds the site first) passed **10/10** on a fresh `npm ci`. `npm run build` built 18 pages.
- **Built site in a browser:** `dist/` served with `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`. In Chromium at 956×440 and at 440×956 (device scale 1, touch), `/play/overdrive/` booted to the Cinder Pass garage, `#overdrive-status` reported `Ride: garage.` and `Save: OK`, and the console showed no errors.
- **Not run here:** the GdUnit4 unit and integration suites.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
