# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `b0a6e55`, on hooray_games branch `hh/hooray-r-zbo.68` (PR #151): the finished step 19 of a 44-step build (PR #150), plus realistic flight (PR #149) and the reverse thrusters.
- What works in this build: flight in two modes (Assisted, and Realistic with momentum, reverse thrusters and a stop), turbo and its refill by skimming rocks, nonstop turbo, shields and hull, the pulse laser with its heat, breaking rock and ice, pickups, the four ships with their paint, the on-screen list of keys, the Shakedown (three gates and three buoys), the Crossing (675 km) and the Atlas.
- What does not exist yet: missiles and a choice of guns (the beam lance and the mass driver exist but no menu fits them), enemies, contracts, sound, a settings screen (the models of the drone, the raider and the ace are in the pack but nothing uses them), and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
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

- Pack: `index.pck`, **3,383,392 bytes**.
- SHA-256: `99c4e27ba58e6191534efc8b176a9761850ee03be25260741efca0cb824e49dc`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** passed at the same commit.
- **Staged copy:** flown from the site's own files in Chromium on a desktop GPU (NVIDIA GB10) at 1600x900 with all four ships, braking in Assisted, then reversing, turning sideways, burning turbo and stopping in Realistic, with no console errors and no failed requests. Frame time was 16.7 ms in open space and up to 22 ms deep in the rings. The site's own pages were opened at 1280x860, 440x956 and 956x440, with no errors.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
