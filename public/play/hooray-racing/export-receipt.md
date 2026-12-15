# Hooray Racing web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `9f9d9642c2451f120f9bb2267a0c10c90def4d16`, from hooray_racing PR #66 (branch `hooray-r-coc/updraft-menus`), rebased on `main` at `3dd0664`. This build has nine tracks.
  - An Updraft keeps the kart aloft for ten seconds.
  - On touch screens the menu cards keep their natural height and leave an empty strip on the right, so a drag there scrolls instead of picking a level.
  - It keeps PR #65's off-road driving, course boundary and WRONG WAY sign, and PR #60's faster AI.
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

- Pack: `index.pck`, **199,576 bytes**.
- SHA-256: `89c2a769503e2c34b15cf1a2f6dd0ee4b21a4e2400d7e1c8dfb2d0a23125905a`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/hooray-racing/`.
- The existing cover and icons are kept. The cover is an older screenshot, not a capture of this build.

## Verification and scope

- **Godot import and Web release export:** passed. The import warned only that the removed gdUnit4 addon is no longer present. All four exported engine files were byte-identical to the site's shared engine.
- **Game tests:** GdUnit4 on Xvfb (the harness's runner) gave **214 tests, 0 failures** on the pinned commit.
- **Browser capture:** a Web export of the pinned commit in Chromium:
  - At 390×664 with 3x device pixels (an iPhone with browser chrome), the 6 racer cards and the 9 track cards fit with no scrolling. Both menus leave an empty strip on the right and empty space below the cards.
  - On a 600×190 touch screen, where the racer menu overflows, a touch drag in the right-hand strip scrolled the cards by 175 px and selected nothing.
- **Website:** `node --test scripts/overdrive.test.mjs` passes 10/10 on a fresh `npm ci`.
- **Not verified:** phone driving feel.
