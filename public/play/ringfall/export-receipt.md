# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `15a95b8c` (hooray_games branch `hh/hooray-r-zbo.31-speed`): the finished steps 1 to 30 of a 44-step build, step 31 (the Blockade), and the changes listed below. It contains everything on `main` at `4bff69fd`.
- What works in this build: everything in the step 29 build (the sortie loop with launching, docking, banking and pressing on; the save, with the flight in progress resumed; the shop, upgrades and loadouts; the Shakedown, free roam, the Crossing (675 km) and the Atlas; Assisted and Realistic flight; the guns, missiles, enemies, lock warnings and touch controls; Intercept, Courier, Salvage, Strike and Bounty contracts, the briefings, named aces and relay stations), and step 31: the eighth campaign contract, the Blockade, with the Smelter fight (spires, turrets, engines and an escape timer, then the furnace core), the ending, a Blockade replay and side jobs as far out as the Blockade once the campaign is complete, and a relay outside the Blockade that the seventh contract lights.
- Changed since the last build (`92480ea2`): turbo kicks to 750 m/s and then builds to 2,000 m/s (the Crossing stays at 750), and uses no tank in free roam and on contracts while no enemy is near. Normal flight levels itself more slowly and banks the view less. On a computer, Q switches between the guns you own in flight, and a panel at the bottom right shows the gun, the missiles left, their keys and the lock.
- Fixed in this build: the moon Kesh and the Forge are solid (a ship could fly inside, where they vanished). Realistic flight's key list has missiles and next target. A missile that cannot fire says why. The Smelter's fire can be seen from the front. On a 375x667 phone the speed no longer covers the objective in the Blockade.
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

- Pack: `index.pck`, **6,563,352 bytes**.
- SHA-256: `e6082b2e8aa48483b1d1f91e2dc02a703904790947f2b4384efe29e75ae8692f`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 928 of 928 passed on this commit (521 unit, 407 integration).
- **Flown by hand in Chromium** on a desktop GPU (NVIDIA GB10): turbo held to 2,000 m/s for up to 21 seconds, into the first rocks; reversing into Kesh from 1,500 m, in this build and in an earlier one without the fix; every gun switched with Q; a missile refused without a lock and fired with one; the Smelter's fire from the front. The whole Blockade was not flown from start to finish by hand. The game's own tests fly it with a scripted pilot.
- **Older saves:** a flight left open in the build this replaces (`92480ea2`) loads and resumes in this exact pack.
- **Staged copy:** opened from the site's own files at 1280x860, 440x956 and 956x440, with no errors.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
