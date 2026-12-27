# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `c756aa8` (hooray_games branch `hh/hooray-r-zbo.25`, PR #158): the finished steps 1 to 25 of a 44-step build, with realistic flight, the reverse thrusters and the touch stick fix. It contains step 24 (PR #157) and everything on `main` at `a5eb102`.
- What works in this build: flight in two modes (Assisted, and Realistic with momentum, reverse thrusters and a stop), turbo and its refill by skimming rocks, nonstop turbo, shields and hull, the pulse laser with its heat, targeting, locks and seeker missiles with their trails, enemy drones and raiders, the gunboat (Divide) and the gun platforms (Kesh and the Inner Ring) with a title-screen switch that turns all enemies off, the lock and missile warnings with their beep, breaking rock and ice, pickups, the four ships with their paint, the on-screen list of keys, the touch stick (now steering for any finger, and at a press on a side of its ring), the Shakedown (three gates, three drones or three buoys, and a training buoy that fires dummy missiles), the Crossing (675 km) and the Atlas.
- What does not exist yet: a choice of weapons (the beam lance, the mass driver, swarm rockets and torpedoes exist but no menu fits them), the ace and the carrier (their models are in the pack but nothing uses them), the Smelter, docking, contracts, sound beyond the warning beep, a settings screen, and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
- Project: `games/ringfall/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: the project's `Web` preset, as a release export, on the Compatibility renderer.
- Source acquisition: exported from a clean checkout of that commit with the steps below. The game's own browser tests then ran against this exact file.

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

- Pack: `index.pck`, **5,267,172 bytes**.
- SHA-256: `a000ee517c8e8e4d42c142b9ec83fb84e59ea4b73b4049b3022a53e8e963712b`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 574 of 574 passed on this commit.
- **Staged copy:** opened from the site's own files in Chromium on a desktop GPU (NVIDIA GB10) at 1280x860, 440x956 and 956x440, with no errors. This exact pack was flown against a gun platform in the Halberd at 1280x720, at 16.7 ms a frame, and into the gunboat's hull in the Bulwark, which came free by itself.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
