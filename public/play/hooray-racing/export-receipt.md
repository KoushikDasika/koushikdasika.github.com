# Hooray Racing web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `ed45ecf03ab05f0aeaf350882e0cf6273f34ba94` (hooray_racing PR #51, branch `fix/racing-glide-depth-hazard-signs`, on `main` at `211971a`, which includes merged PRs #49 and #50).
- Project: `games/racing/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: unchanged upstream `Web`, release export, `variant/thread_support=false`, GL Compatibility, no GDExtensions or service worker.
- Source acquisition: `git archive` of `games/racing/game` at the pinned commit, with `addons/`, `tests/`, `e2e/`, `reports/` and `build/` removed before import and export, so none of them can ship.

## Reproduction

With a clean checkout of the pinned commit and Godot 4.7.2 plus matching templates, from `games/racing/game`:

```sh
godot --headless --path . --import
godot --headless --path . --export-release Web build/web/index.html
```

In the website worktree, first compare `index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` with their `public/play/engine/godot.*` counterparts. All four were byte-identical for this export; the shared engine is unchanged. Then stage with:

```sh
node scripts/add-godot-game.mjs <export-directory> hooray-racing
```

The staging script only rewrites engine/pack URLs and byte sizes in the upstream HTML shell, and copies the pack and available icons. Runtime source was assembled in an ignored local cache, not the sibling source checkout.

## Artifact

- Pack: `index.pck`, **146,892 bytes**.
- SHA-256: `3deb2f818a1239ccc98de9357f8531ac4c8881e89051965784f5cccdf9770796`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/hooray-racing/`.
- Existing cover and icons are retained; the cover is an existing screenshot, not a new visual capture of this build.

## Verification and scope

- Godot import and Web release export: passed. All four exported engine files compared byte-for-byte equal to the site's shared engine before staging.
- Game tests at the pinned commit: GdUnit4 **162 tests, 4 failures**. The same four `scene_3d_test` cases also fail on unmodified `main`.
- Browser capture of the pinned build (Chromium, 390×844 portrait) checked:
  - the Inbox Zero Falls climb;
  - the lip, where the GLIDE / LAND sign has faded;
  - the mid-glide hoops clearing the winged kart;
  - touchdown on the pad, with the kart drawn over the magenta/white markings.
- An earlier Playwright run of the game's hazard journey (same label code) showed warnings readable at the parking stand-off. The full journey times out in its route driver on unmodified `main` too, so it was not used as a gate.
- Website: `node --test scripts/overdrive.test.mjs` passes all Hooray Racing checks. The one failure is the browser acceptance entry point, which needs `playwright-core`; it is missing from `node_modules` and fails identically on `master`.
