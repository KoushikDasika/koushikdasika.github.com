# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `a78bd51e` (hooray_games branch `hh/hooray-r-zbo.29-fixes`): the finished steps 1 to 28 of a 44-step build, and step 29 with the faults found by flying it fixed. Its game code contains everything on `main` at `252317c4`.
- What works in this build: everything in the step 28 build (the sortie loop with launching, docking, banking and pressing on; the save, with the flight in progress resumed from the title or the hangar; the shop, upgrades and loadouts; the Shakedown, free roam, the Crossing (675 km) and the Atlas; Assisted and Realistic flight; the guns, missiles, enemies, lock warnings and touch controls), and new in step 29: the eight-contract campaign with its briefings (contracts 1 to 7 can be flown; the eighth, the Blockade, cannot be taken yet), Strike and Bounty contracts, the named aces, relay stations that light when a campaign contract is docked and are start points and docks from then on, larger patrols farther out, and wreckage in the Salvage contract's wreck field.
- Fixed in this build: resuming a flight inside a ring (or launching from a relay there) drew no rock for over a second while every rock was solid. The step 28 build had this fault.
- Known fault: in a computer window narrower than about 1,160 px, the one-line key list that shows 20 seconds into a flight covers the speed readout. H opens the full list, which does not.
- What does not exist yet: the Smelter and the Blockade, sound beyond the warning beep, a settings screen, and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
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

- Pack: `index.pck`, **5,505,696 bytes**.
- SHA-256: `d026a1b7d5794e2c41aac3f52ebb276c66094d0945e5d1200a9a1d08dbe20fad`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 829 of 829 passed on this game code.
- **Strike and Bounty:** the campaign's Strike at Kesh and Bounty in the Inner Ring were flown in Chromium on a desktop GPU (NVIDIA GB10), the Strike from 4 km out on its covered side, the Bounty with a page reload and RESUME FLIGHT halfway. No errors. The game's own tests win the Strike in a Halberd and the Bounty in a Shade in at least 6 of 10 seeds, and fly contracts 1 to 7 back to back on one save.
- **Menus:** the contract board and the briefings were looked at in 1280x720, 956x440, 440x956 and 375x667, at four points of the campaign. Nothing is cut off.
- **Older saves:** a save from the step 28 build with bought ships, weapons and upgrades, and a Salvage contract left half done, loads and resumes in this exact pack.
- **Staged copy:** opened from the site's own files at 1280x860, 440x956 and 956x440, with no errors.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
