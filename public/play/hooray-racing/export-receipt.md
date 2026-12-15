# Hooray Racing web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `256f0be3f714134d249bf9125d4a12a2173c8a76`, from hooray_racing PR #65 (branch `hooray-r-k2x/offroad-menus`), on `main` at `07165e7`. This build has nine tracks. The racer and track menus fit phone screens without scrolling. The player can drive off-road up to a dashed course boundary where there is level ground, and falls back to the road where there is a drop. A WRONG WAY sign appears when driving against the course. It keeps PR #60's faster AI.
- Project: `games/racing/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: the unchanged upstream `Web` preset, as a release export:
  - `variant/thread_support=false`
  - GL Compatibility
  - no GDExtensions and no service worker
- Source acquisition: a `git archive` of `games/racing/game` at the pinned commit. `addons/`, `tests/`, `e2e/`, `reports/` and `build/` were removed before import and export, so none of them can ship.

## Reproduction

From `games/racing/game` in a clean archive of the pinned commit, with Godot 4.7.2 and matching templates:

```sh
godot --headless --path . --import
godot --headless --path . --export-release Web build/web/index.html
```

Before staging, compare `index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` with their `public/play/engine/godot.*` counterparts in the website worktree. All four were byte-identical (`cmp`) for this export, so the shared engine is unchanged. Then stage the export:

```sh
node scripts/add-godot-game.mjs <export-directory> hooray-racing
```

The staging script does two things:

- In the upstream HTML shell, it rewrites only the engine and pack URLs and their byte sizes.
- It copies the pack and the available icons.

## Artifact

- Pack: `index.pck`, **198,760 bytes**.
- SHA-256: `b32a0bd8bde53dd4225b3e35c9be7689b9cd00e8f001813f6a2fa71d68881c89`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/hooray-racing/`.
- The existing cover and icons are kept. The cover is an older screenshot, not a capture of this build.

## Verification and scope

- **Godot import and Web release export:** passed. The import warned only that the removed gdUnit4 addon is no longer present. All four exported engine files were byte-identical to the site's shared engine.
- **Game tests:** GdUnit4 on Xvfb (the harness's runner) gave **211 tests, 0 failures** on the pinned commit.
- **Browser capture:** a Web export of the pinned commit in Chromium:
  - At 390×664 with 3x device pixels (an iPhone with browser chrome), the 6 racer cards and the 9 track cards (3×3, with taglines) fit with no scrolling.
  - On The Build Circuit at 390×844, the kart drove off-road onto the verge, capped at about 136 speed, with the boundary dashes visible. A U-turn showed the WRONG WAY sign and arrow.
- **Website:** `node --test scripts/overdrive.test.mjs` passes 10/10 on a fresh `npm ci`.
- **Not verified:** phone driving feel.
