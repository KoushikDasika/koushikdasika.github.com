# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `7986931cb42d6c93110c53f7b631f79953683ae6`, `main` of hooray_racing (the merge of PR #121).
  - What it changes from the previous export (`ff014bc`, the CHEATS build):
    - Every garage-wizard decision fits on one page at every phone size. With every gun earned, CARRY shows all 14 guns at once as one-line chips, with the four carried slots numbered and one stats line for the starting gun.
    - The CHEATS screen and the GARAGE fit one page too. Four garage effect lines are shorter so none is cut off at 375x667 ("-0.2 s recharge", "-0.3 s recharge", "+15% ally dmg", "+20% pickups").
    - Folding the layout waits for a finger to lift, so a row is never rebuilt under a tap.
    - Also on main since then: "Catch the Coin" changes (PR #120) are in other games, not Overdrive.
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

- Pack: `index.pck`, **620,696 bytes** (previously 613,848).
- SHA-256: `2dc73e7bbe1c759aad42a4fdb0bd48f0264b6eada0060d1c7ed52da3eb69c989`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is unchanged (the previous build's `route-toll-crown` capture); this build does not change the cover.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files were byte-identical to the site's shared engine, so `public/play/engine/` is unchanged.
- **Game web journey:** the game's own Playwright suite ran against this exact pack (`GAME_BUILD` = the SHA-256 above) in Chromium on the GPU renderer: **3/3** in 173 s.
- **Game unit and integration suites:** PR #121 ran the full GdUnit4 suite once before its last two fixes (1269 test cases, 0 failures); after them only the touched suites were rerun, all green. Not rerun on the merge commit.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
