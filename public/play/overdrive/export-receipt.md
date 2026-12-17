# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `e7b110b266df7b2b46ad5a1b0e8879c730e51323`, the tip of branch `overdrive/hooray-r-grw` (hooray-r-grw, RESUME RUN survives a closed tab).
  - **This build is from unmerged work.** The commit is hooray_racing PR #103, one commit on `main` at `ced0e89` (the merge of PR #102, the garage wizard). PR #103 was open, not merged, when this export was made.
  - What it changes from the previous export (`24014b3`, the garage wizard): the ride checkpoint is kept in localStorage instead of sessionStorage, so RESUME RUN survives closing the tab and opening the game again from a link.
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

- Pack: `index.pck`, **392,356 bytes** (previously 392,388).
- SHA-256: `09e544afeeaaec861868f993df12b42cc14eb443cbb52459a81b415b2c85a908`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is unchanged (the previous build's `route-toll-crown` capture); this build does not change the ride.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files were byte-identical to the site's shared engine, so `public/play/engine/` is unchanged.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) against this export (`GAME_BUILD` set to the pack SHA-256 above) in Chromium on the GPU renderer passed **3/3** in 168 s. Its resume step clears sessionStorage before a reload, as a closed tab would, and still finds RESUME RUN. It walks the garage wizard by mouse, keys and thumb at 440x956 and 956x440, and covers STORY and ARCADE mode, RESUME RUN after a reload, phone touch controls, rotation, resize and focus loss, and a banked campaign that clears later highways and their bosses.
- **Game unit and integration suites (same commit, PR #103):** GdUnit4 894 test cases, 0 failures.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
