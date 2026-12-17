# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `c7573d9f5015378a4a39a5e6af5901eaacf55a7b`, the tip of branch `overdrive/hooray-r-dn6` (hooray-r-dn6, hooray-r-tc1 and hooray-r-ydr together).
  - **This build is from unmerged work.** The commit is hooray_racing PR #104, one commit on `main` at `1e1a59f` (the merge of PR #103, the closed-tab resume fix). PR #104 was open, not merged, when this export was made.
  - What it changes from the previous export (`e7b110b`, the closed-tab resume fix):
    - Show, don't tell: no text warns of hazards ahead. Only the repair gates and a louder, pulsing OVERDRIVE APPROACHING still use words.
    - The partner picks its own lanes and dodges every barrier on its own.
    - Both OVERDRIVE stretches are twice as long (50–68 s and 115–135 s).
    - The second Raider comes at 92 s.
    - A lock ring runs at least 0.6 s before its shot.
    - Road cash is worth 4 credits, and the garage's top rank costs 330.
    - The save keeps three checksummed copies and sets aside an unreadable one instead of overwriting it.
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

- Pack: `index.pck`, **399,808 bytes** (previously 392,356).
- SHA-256: `699449236cb6a4be8e571c434cab153a7daf2453969efb0210ce50229b6b9377`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is unchanged (the previous build's `route-toll-crown` capture); this build does not change the cover.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files were byte-identical to the site's shared engine, so `public/play/engine/` is unchanged.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) ran against this export (`GAME_BUILD` set to the pack SHA-256 above) in Chromium on the GPU renderer. It passed **3/3** in 168 s.
  - Journey 1 now also tears the saved primary copy, deletes its backup and reloads. The garage restores the bank and sets the bad copy aside.
  - The OVERDRIVE-window and Raider checks follow the new timings.
  - Unchanged coverage: walking the garage wizard by mouse, keys and thumb at 440x956 and 956x440; STORY and ARCADE mode; RESUME RUN after a reload; phone touch controls, rotation, resize and focus loss; and a banked campaign that clears later highways and their bosses.
- **Game unit and integration suites (same commit, PR #104):** GdUnit4, 914 test cases, 0 failures.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
