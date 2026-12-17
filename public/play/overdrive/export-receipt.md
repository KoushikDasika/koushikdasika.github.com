# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `24014b3dea70295e496f891160af0bb215d73333`, the tip of branch `overdrive/hooray-r-avs` (hooray-r-avs, the garage wizard).
  - **This build is from unmerged work.** The commit is hooray_racing PR #102, one commit on `main` at `0b22675` (the merge of PR #101). PR #102 was open, not merged, when this export was made.
  - What it adds to the previous export (`897074c`, whose PRs #99–#101 are now merged): the garage is a no-scroll wizard. One step per screen (MODE, ROUND, RIDER, GUN, PARTNER, GARAGE, READY; six in Arcade) with BACK and NEXT. READY shows each choice with CHANGE and a gold LAUNCH RUN; returning players open on READY. Every other menu screen pages by tap instead of scrolling. The last rider, gun and partner are saved.
  - Eight rounds in a fixed order, Story and Arcade modes, STAGE SELECT after Round 8, and RESUME RUN are unchanged from the previous export.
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

- Pack: `index.pck`, **392,388 bytes** (previously 374,636).
- SHA-256: `59ae1b2ed05ea418d69784cd2e94370b2a27ec792d733c31ae8ae70431efddb0`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is unchanged (the previous build's `route-toll-crown` capture); this build does not change the ride.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files were byte-identical to the site's shared engine, so `public/play/engine/` is unchanged.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) against this export (`GAME_BUILD` set to the pack SHA-256 above) in Chromium on the GPU renderer passed **3/3** in 167 s. It walks the garage wizard by mouse, keys and thumb at 440x956 and 956x440, and covers STORY and ARCADE mode, RESUME RUN after a reload, phone touch controls, rotation, resize and focus loss, and a banked campaign that clears later highways and their bosses.
- **Game unit and integration suites (same commit, PR #102):** GdUnit4 894 test cases, 0 failures.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
