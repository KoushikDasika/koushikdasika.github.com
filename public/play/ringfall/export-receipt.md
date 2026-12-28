# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `f3798a78` (hooray_games branch `hh/hooray-r-zbo.drones`, pull request #170): the finished steps 1 to 33 of a 44-step build and the changes listed below. It contains everything on `main` at `104b8414` and step 33's branch at `ae3f2b3b`. It does not contain step 40 (sound), which finished after this export.
- What works in this build: everything in the last build (the sortie loop with launching, docking, banking and pressing on; the save, with the flight in progress resumed; the shop, upgrades and loadouts; the Shakedown, free roam, the Crossing (675 km) and the Atlas; Assisted and Realistic flight; the guns, missiles, enemies, lock warnings and touch controls; Intercept, Courier, Salvage, Strike and Bounty contracts, the briefings, named aces and relay stations; the Blockade, the Smelter fight and the ending; turbo to 2,000 m/s, solid moons, gun switching and the weapon panel), and steps 32 and 33: the Graveyard's wrecks. A freighter torn in two with a 150 m gap to fly through, a smaller freighter, a broken station arc, three more freighter halves and 46 pieces of cargo and plate. Ships collide with them, shots stop on them, and a close pass refills turbo as a rock does. The third campaign contract's five cores sit in the wrecks. On other flights three swarms of four drones cling to the hulls and a raider pair patrols.
- Changed since the last build (`f8c12a7a`), both at the owner's request after flying it:
  - Drones. They are drawn at least 40 px long at 720 px (26 before), fly at 190 m/s (320 before, faster than every ship), come 3 to 5 to a swarm in the Scatter (6 to 10 before), attack at most three at a time while the rest wait 320 to 450 m out, and give up when left 1,200 m behind.
  - The mouse. A captured mouse now springs back to the centre when the hand stops, with a straight response, so a movement nudges the nose and letting go flies straight. C switches to the stick that holds, which now takes 2,000 px of travel for a full turn (500 before). `[` and `]` change the sensitivity of either, nine levels. Both choices are saved.
- Known limits: resuming a flight in the middle of the Smelter fight starts the fight again at full strength. Drones are not stopped by the Graveyard's wrecks: they can fly through a hull. The wrecks' rooms are dark hull lit by lamps, not the mockup's teal and amber.
- What does not exist yet: sound beyond the warning beep (step 40 is built, in pull request #171, and not in this export), a settings screen, and the scenery of Kesh Trench, the Forge and the Storm Deck.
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

- Pack: `index.pck`, **7,634,432 bytes**.
- SHA-256: `7c2efe9357e46950fa27261fa3aa81dccc5b4a081419c327b81da3037ae61fb7`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 960 of 960 passed on this commit (537 unit, 423 integration).
- **Watched in the game's own renderer** (a throwaway scene test, 1280x720): a swarm of five drones against a braking ship. Three attacked at about 160 m and two held at about 380 m. Against a ship flying on at cruise, all five fell behind and gave up within 12 seconds.
- **Watched in Chromium** on a desktop GPU (NVIDIA GB10), in this exact pack: `[`, `]` and C change the saved mouse settings and the banner says so; a click captures the mouse; both settings survive a reload. The Graveyard's Atlas view, and the third campaign contract launched 350 m from the gap at 1280x720 and 956x440, with no errors.
- **Older saves:** a flight left open in the build this replaces (`f8c12a7a`), with bought ships, weapons and upgrades, loads and resumes in this exact pack.
- **Staged copy:** opened from the site's own files at 1280x860, 440x956 and 956x440, with no errors.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** how either mouse stick feels in a hand (a browser test cannot move a captured pointer, so its arithmetic is tested and its feel is not); how hard a drone fight is for a person (the scripted pilot aims perfectly); frame rate, thumb comfort and feel on a physical phone.
