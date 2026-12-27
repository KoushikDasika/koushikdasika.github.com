# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `92480ea2` (hooray_games branch `hh/hooray-r-zbo.31-site`): the finished steps 1 to 30 of a 44-step build, and step 31 (the Blockade) with the faults found by flying it fixed. Its game code contains everything on `main` at `4bff69fd`.
- What works in this build: everything in the step 29 build (the sortie loop with launching, docking, banking and pressing on; the save, with the flight in progress resumed; the shop, upgrades and loadouts; the Shakedown, free roam, the Crossing (675 km) and the Atlas; Assisted and Realistic flight; the guns, missiles, enemies, lock warnings and touch controls; Intercept, Courier, Salvage, Strike and Bounty contracts, the briefings, named aces and relay stations), and new in step 31: the eighth campaign contract, the Blockade, with the Smelter fight (spires, turrets, engines and an escape timer, then the furnace core), the ending, a Blockade replay and side jobs as far out as the Blockade once the campaign is complete, and a relay outside the Blockade that the seventh contract lights.
- Changed in this build: the mouse steers far more gently (a captured mouse takes 500 screen pixels, not 144, to the hardest turn, with a power curve from the centre), and shots bend toward a target within 5 degrees of the nose with a mouse, keys or a gamepad (6 degrees on touch, as before), with a crosshair that turns red while they will.
- Fixed in this build: in a computer window narrower than about 1,160 px, the one-line key list no longer covers the speed readout. A gun platform's aiming line ends at the rock that covers you. A target's name near the edge of a small phone is no longer cut.
- Known limits: resuming a flight in the middle of the Smelter fight starts the fight again at full strength.
- What does not exist yet: sound beyond the warning beep, a settings screen, and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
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

- Pack: `index.pck`, **6,556,572 bytes**.
- SHA-256: `b92f04e1cfa7978b64e14107f0d056a16626aa0839a5de4fb2566e347b6c6999`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 903 of 903 passed on this commit (505 unit, 398 integration).
- **The Blockade:** every phase of the fight was started and looked at in Chromium on a desktop GPU (NVIDIA GB10) at 1280x720, 956x440 and 440x956: the approach, the turrets, the engines, the open furnace, and the break-up with the ending. No errors. The whole fight was not flown from start to finish by hand. The game's own tests fly it with a scripted pilot.
- **Older saves:** a flight left open in the step 29 build, the one this replaces, loads and resumes in this exact pack.
- **Staged copy:** opened from the site's own files at 1280x860, 440x956 and 956x440, with no errors.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
