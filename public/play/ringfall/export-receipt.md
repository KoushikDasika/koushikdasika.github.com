# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `0308656`, the tip of hooray_games PR #141 (`hh/hooray-r-zbo.15`), not yet merged to `main`. It is step 15 of a 44-step build.
- What works in this build: flight, turbo and its refill by skimming rocks, nonstop turbo, shields and hull, the four ships with their paint, the Shakedown, the Crossing (675 km) and the Atlas (all 11 regions).
- What does not exist yet: firing (the buttons are drawn but do nothing), enemies, contracts, sound, a settings screen, and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
- Project: `games/ringfall/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: the project's `Web` preset, as a release export, on the Compatibility renderer.
- Source acquisition: the pack below is the exact file the game's own browser tests ran against at that commit.

## Reproduction

From `games/ringfall/game` in a clean checkout of the pinned commit, with Godot 4.7.2 and matching templates:

```sh
godot --headless --path . --import
godot --headless --path . --export-release Web build/web/index.html
```

Before staging, compare `index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` with their `public/play/engine/godot.*` counterparts. All four were byte-identical to the shared engine for this export, so the shared engine is unchanged. Then stage the export:

```sh
node scripts/add-godot-game.mjs <export-directory> ringfall
```

The staging script rewrites only the engine and pack URLs and their byte sizes in the upstream HTML shell, and copies the pack and icons.

## Artifact

- Pack: `index.pck`, **2,913,968 bytes**.
- SHA-256: `3e5058b186a7d170ab96036e6bd6cc84690db32ba617d8ee1c12666118afde6f`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of this build in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** passed at the same commit.
- **Staged copy:** flown from the site's own files in Chromium on a desktop GPU (NVIDIA GB10) at 1600x900, through the ice ring and the rock ring, with no console errors and no failed requests. Frame time held at 16.7 ms with about 1,900 rocks drawn.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
