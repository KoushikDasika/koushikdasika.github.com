# Hooray Racing web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `1b3ee0d3a72a9d53909b05d39f56eadd3ef02ae3`, from hooray_racing PR #60 (branch `hooray-r-gc6/faster-ai`), on `main` at `b7891f7`. This build has nine tracks. AI racers are 16–21 s faster per lap on every track (cruise 1.3x, gentler bend braking, a 6% top-speed allowance), and a kart held still by a solid wall now backs out. It keeps PR #56's runway arrows and hunting Hotfix Meteors.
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

- Pack: `index.pck`, **193,528 bytes**.
- SHA-256: `5dd67040137e1d2f19a3ed3d8793f5a8907fddd6e216105d573ffd1d8ceae0ae`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/hooray-racing/`.
- The existing cover and icons are kept. The cover is an older screenshot, not a capture of this build.

## Verification and scope

- **Godot import and Web release export:** passed. The import warned only that the removed gdUnit4 addon is no longer present. All four exported engine files were byte-identical to the site's shared engine.
- **Game tests:** GdUnit4 on Xvfb (the harness's runner) gave **203 tests, 0 failures** on the pinned commit.
- **AI pace:** mean AI first laps (60 Hz, seed 42), main → this build:
  - The Build Circuit 90.0 → 70.9 s; Legacy Codebase 82.8 → 64.9 s; Cloud Region us-east 90.2 → 71.7 s.
  - Mount Compile 89.0 → 68.6 s; Elevator Pitch 96.9 → 80.9 s; Inbox Zero Falls 84.0 → 67.5 s.
  - Quarterly Peaks 107.1 → 85.8 s; Data Lake Archipelago 96.1 → 77.5 s; Moonshot Base 118.8 → 98.1 s.
  - The keyboard test driver keeps the original pace; its two-lap race times are unchanged.
- **Browser smoke:** this exact export ran a keyboard-driven Moonshot Base race in Chromium at 390×844 portrait through the crater field (start, glide and meteor field all rendered).
- **Website:** `node --test scripts/overdrive.test.mjs` passes 10/10 on a fresh `npm ci`.
- **Not verified:** phone driving feel.
