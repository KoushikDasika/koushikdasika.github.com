# Hooray Racing web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `d134b4d0e6812f32a83afdf24420cfa8e93e1a0f`, from hooray_racing PR #56 (branch `fix/racing-arrows-meteors`). PR #56 was merged into `main` as `87219d7`; `games/racing/game` there is identical to the pinned commit (empty `git diff`). This build has nine tracks. The glide landing pad is replaced by runway arrows shown only while gliding, there are 6 glide hoops instead of 8, and Hotfix Meteors now hunt the player through Moonshot Base's crater field.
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

- Pack: `index.pck`, **192,568 bytes**.
- SHA-256: `ff0b04c298d7bd2b5996656e1e9f5e96f67946eb8332d641eb2fa1383ba790b9`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/hooray-racing/`.
- The existing cover and icons are kept. The cover is an older screenshot, not a capture of this build.

## Verification and scope

- **Godot import and Web release export:** passed. The import warned only that the removed gdUnit4 addon is no longer present. All four exported engine files were byte-identical to the site's shared engine.
- **Game tests:** GdUnit4 on Xvfb (the harness's runner) gave **202 tests, 0 failures** on the pinned commit. Moonshot Base AI first laps are 116–124 s. The keyboard bot does not dodge; its two-lap Moonshot race took 281 s, inside the 150–330 s band.
- **Browser capture:** a Web export of the pinned commit was captured in Chromium at 390×844 portrait on Moonshot Base.
  - A glide shows the white runway arrows and no striped pad.
  - The crater field shows hunting meteor rings landing on the kart's path; the non-dodging bot was hit 10 times crossing it.
- **Website:** `node --test scripts/overdrive.test.mjs` passes 10/10 on a fresh `npm ci`.
- **Not verified:** phone driving feel.
