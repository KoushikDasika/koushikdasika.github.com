# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `94a10adcad00b0a11633e19e5e5126d80af1443c`, the tip of hooray_racing PR #122 (`hh/hooray-r-8i8.12`), not yet merged to `main`. It is `main` 7986931 plus the boss rush.
  - What it changes from the previous export (`7986931`, the one-page wizard build):
    - Toll Crown ends in a boss rush before the Grand Toll: the Warden, Prism Hauler, Keel Battery, Stride Engine, Gale Anchor, Marquee, Breakwater, the Piston Twins and the Gridlock Marshal return in order, each in the Tollmaster's gold and black over its own model and attacks.
    - Each rush boss is sized to fall in about 15 s (12-18 s band for the balance rider); tells stay 1.6 s and every attack keeps its escape lane and caps. A short lull with the center repair sits between bosses, and each rush boss's entry is a checkpoint.
    - The Grand Toll's two forms then fight as before.
  - Still silent: the game has no audio.
- Project: `games/overdrive/game`.
- Exporter and matching templates: Godot **4.7.2.stable** (`4.7.2.stable.official.ed1daf0bf`), standard build.
- Preset: the unchanged upstream `Web` preset, as a release export:
  - `variant/thread_support=false`
  - GL Compatibility
  - no GDExtensions and no service worker
  - its `exclude_filter` keeps `addons/gdUnit4/`, `tests/`, `e2e/`, `build/` and `reports/` out of the pack.
- Source acquisition: a clean detached worktree of the pinned commit; the pack below is the exact file the game's web journeys ran against.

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

- Pack: `index.pck`, **625,416 bytes** (previously 620,696).
- SHA-256: `c34db954429a00b31fcfac200d2d2ae37f5cbf9ee7026cda7db9837aff8544b9`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is unchanged (the previous build's `route-toll-crown` capture); this build does not change the cover.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files were byte-identical to the site's shared engine, so `public/play/engine/` is unchanged.
- **Game web journey:** the game's own Playwright suite ran against this exact pack (`GAME_BUILD` = the SHA-256 above) in Chromium on the GPU renderer (ANGLE, NVIDIA GB10): **3/3** in 151 s. Journey 1 now rides on to the first rush boss and captures it at 440x956 and 956x440.
- **Game unit and integration suites:** on the same commit and worktree, GdUnit4 under Xvfb: **1296 test cases, 0 failures, 0 errors**. Script check: 203 scripts, 0 failed. Smoke and Linux export both printed HOORAY_READY.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
