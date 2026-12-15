# Hooray Racing web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `ad605cb625f9dca36f2cae331ba32a844e65d608`, from hooray_racing PR #55 (branch `fix/racing-t08.9-moonshot-base`, Moonshot Base). It sits on `main` at `a696056`, which already includes the merged PRs #53 (Quarterly Peaks) and #54 (Data Lake Archipelago). This build has nine tracks.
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

- Pack: `index.pck`, **188,192 bytes**.
- SHA-256: `403f02f71ef67152123feb96acdb333d296c673d3e24a79942de55a947dd2a3a`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/hooray-racing/`.
- The existing cover and icons are kept. The cover is an older screenshot, not a capture of this build.

## Verification and scope

- **Godot import and Web release export:** passed. The import warned only that the removed gdUnit4 addon is no longer present. All four exported engine files were byte-identical to the site's shared engine.
- **Game tests:** GdUnit4 on Xvfb (the harness's runner) gave **196 tests, 0 failures**. The run used `fix/racing-t08.9-moonshot-base` before it was rebased onto the merge of PR #54. The rebase changed no files (`git diff` between the two commits is empty), so the tree is identical to the pinned commit.
- **Game e2e:** the keyboard journey, limited locally to Moonshot Base, passed 3/3 journeys (2.8 minutes), including starting the track with key 9 and passing CP1 in portrait and landscape.
- **Browser capture:** the staged site build was served from `dist/` and captured in Chromium at 390×844 portrait.
  - Quarterly Peaks: driving, and a glide through the hoops to the pad.
  - Data Lake Archipelago: driving, and the glide over the lake gap.
  - Moonshot Base: the start grid beside the dome, a low-gravity glide, and a Hotfix Meteor ring around a kart in the crater field.
  - Every track started on the shared engine and drove normally.
- **Website:** `node --test scripts/overdrive.test.mjs` passes 10/10 on a fresh `npm ci`.
- **Not verified:** phone driving feel.
