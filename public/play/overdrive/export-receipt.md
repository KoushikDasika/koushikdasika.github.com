# Hooray Overdrive web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `ff014bcbd52a242fe77104639850fa52f0bfa9e9`, the tip of branch `overdrive/hooray-r-887` (the CHEATS screen).
  - **This build is from unmerged work.** The commit is hooray_racing PR #119, one commit on `main` at `7776491` (the merge of PR #118). PR #119 was open, not merged, when this export was made.
  - What it changes from the previous export (`c7573d9`, show don't tell):
    - Every boss is its own machine, with its own silhouette and its own attacks: Warden, Prism Hauler, Keel Battery, Stride Engine, Gale Anchor, Marquee, Breakwater, Piston Twins, Gridlock Marshal, Grand Toll and Crown Runner. No boss shares an attack.
    - Each boss drops its own gun when beaten, and the Grand Toll drops TOLLBREAKER.
    - Your partner talks to you through the run, and the partner's loss on the Spire plays out.
    - When you win, the game collects any cash the boss dropped that is still on the road.
    - A CHEATS screen on the MODE step replaces the save code: ALL ROUNDS, ALL GUNS, MAX GARAGE, EXPERT and SOLO OFF. Cheated runs stay off the score tables and show a CHEATS tag.
    - A "by Koushik Dasika" mark on every screen.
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

- Pack: `index.pck`, **613,848 bytes** (previously 399,808).
- SHA-256: `658e960f31855951dd3aa6c410ca75bca3e0b15c101d5b08093dc2f8745c8bcc`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/overdrive/`.
- Icons and splash (`index.icon.png`, `index.apple-touch-icon.png`, `index.png`) are byte-identical to the previous export.
- The catalogue cover, `/assets/images/games/overdrive.png`, is unchanged (the previous build's `route-toll-crown` capture); this build does not change the cover.

## Verification and scope

- **Godot import and Web release export:** both exited 0. All four exported engine files were byte-identical to the site's shared engine, so `public/play/engine/` is unchanged.
- **Game web journey:** the game's own Playwright suite (`e2e/playwright.config.js`) ran against this exact pack (`GAME_BUILD` set to the pack SHA-256 above) in Chromium on the GPU renderer. It passed **3/3** in 173 s.
  - Journey 1 now also opens CHEATS on the MODE step, switches ALL ROUNDS on (stage select opens on every round) and off again.
  - The phone journey taps SOLO OFF on and off by thumb.
  - Unchanged coverage: the garage wizard by mouse, keys and thumb at 440x956 and 956x440; STORY and ARCADE mode; RESUME RUN after a reload; the torn-save restore; phone touch controls, rotation, resize and focus loss; and a banked campaign that clears later highways and their bosses.
  - Godot web exports are not byte-reproducible run to run: an earlier export of the same commit gave a different pack hash. The pack published here is the one the journeys ran against.
- **Game unit and integration suites:**
  - One full GdUnit4 run on the first version of the CHEATS commit (`a234218`, before the rebase onto `main`): 1262 test cases, 2 failures, both golden screen reads in `campaign_graph_test` that now include the CHEATS button.
  - Those were fixed in the test, and only the affected suites were rerun on `ff014bc`: `campaign_graph_test` 12/12, `cheats_test` 13/13, `cheats_scene_test` 9/9, `watermark_test` 4/4, `mode_select_test` 6/6.
  - The full suite was not rerun on `ff014bc`.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** feel, thumb comfort and frame rate on a physical phone.
