# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `f8c12a7a` (hooray_games branch `hh/hooray-r-zbo.31-after`): the finished steps 1 to 31 of a 44-step build and the changes listed below. It contains everything on `main` at `b73b61c7`.
- What works in this build: everything in the step 29 build (the sortie loop with launching, docking, banking and pressing on; the save, with the flight in progress resumed; the shop, upgrades and loadouts; the Shakedown, free roam, the Crossing (675 km) and the Atlas; Assisted and Realistic flight; the guns, missiles, enemies, lock warnings and touch controls; Intercept, Courier, Salvage, Strike and Bounty contracts, the briefings, named aces and relay stations), and step 31: the eighth campaign contract, the Blockade, with the Smelter fight (spires, turrets, engines and an escape timer, then the furnace core), the ending, a Blockade replay and side jobs as far out as the Blockade once the campaign is complete, and a relay outside the Blockade that the seventh contract lights.
- Changed since the last build (`92480ea2`): turbo kicks to 750 m/s and then builds to 2,000 m/s (the Crossing stays at 750), and uses no tank in free roam and on contracts while no enemy is near. Normal flight levels itself more slowly and banks the view less. On a computer, Q switches between the guns you own in flight, and a panel at the bottom right shows the gun, the missiles left, their keys and the lock. When the Smelter breaks up, its sections drift about 200 m apart, and the aim ring and the target bracket stay hidden until the break-up is over. The Smelter's hull and lights are brighter.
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

- Pack: `index.pck`, **6,559,224 bytes**.
- SHA-256: `103cb04dd815cdcbc5984806cec816c5a49a8258a459521ee77df8a64df44016`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 930 of 930 passed on this commit (521 unit, 409 integration).
- **Watched in Chromium** on a desktop GPU (NVIDIA GB10), in this exact pack: the Smelter's break-up, starting 2.6 km away, through to the ending text. A test option skipped the fight to its last step.
- **Flown by hand in an earlier pack from this branch** (`15a95b8c`), and not again in this one: turbo held to 2,000 m/s for up to 21 seconds, into the first rocks; reversing into Kesh from 1,500 m; every gun switched with Q; a missile refused without a lock and fired with one; the Smelter's fire from the front. The whole Blockade was not flown from start to finish by hand in either pack. The game's own tests fly it with a scripted pilot.
- **Older saves:** a flight left open in the build this replaces (`92480ea2`) loads and resumes in this exact pack.
- **Staged copy:** opened from the site's own files at 1280x860, 440x956 and 956x440, with no errors.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
