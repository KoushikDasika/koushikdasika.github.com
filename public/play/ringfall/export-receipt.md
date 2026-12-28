# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `d4423c04`, the merge of two hooray_games branches that were both waiting for their pull requests when this was exported: `hh/hooray-r-zbo.37` at `fc0735bf` (step 37, Kesh and the Trench zone, pull request #179; it holds `main` at `315d896f`) and `hh/hooray-r-zbo.38` at `c380141b` (step 38, the storm towers model, pull request #178; it holds step 41, pull request #175). The merge has one conflict, in `games/ringfall/game/scripts/main.gd`: step 41's menu rectangles are kept and the status line keeps step 37's Trench keys after the Forge's. The commit is the start of branch `hh/hooray-r-zbo.39` and reaches GitHub with step 39's pull request; until then it can be rebuilt from the two commits named here.
- What works in this build: everything in the last build (the sortie loop with launching, docking at the carrier's lights, banking and pressing on; the save, with the flight in progress resumed; the shop, upgrades and loadouts; the Shakedown, free roam, the Crossing (675 km) and the Atlas; Assisted and Realistic flight; the guns, missiles, enemies, lock warnings and touch controls; Intercept, Courier, Salvage, Strike and Bounty contracts, the briefings, named aces and relay stations; the Blockade, the Smelter fight and the ending; turbo to 2,000 m/s, solid moons, gun switching and the weapon panel; the Graveyard's wrecks and the Forge; the calmer drones and the sprung mouse stick; sound; settings, the pause menu and how to play; the game's own icon). New here: Kesh and the Trench zone, described below.
- Changed since the last build (`f8125195`):

  - Kesh and the Trench zone (step 37). Kesh, a moon 40 km across, stands 172.5 km along the map and 32 km beside the lane, drawn with the cratered moon shader, with the Trench as a dark line over its top and a glowing approach funnel (2 km long, with chevrons) at each end. The Trench is a canyon of 40 seeded sections of 1 km built from step 36's kit: 700 m wide at the rim, 400 m at the floor and 500 m deep, with narrows that pinch the floor to 250 m, steps that drop it 120 m, a bridge about every 3 km, and rigs and cabins on the walls. Flying into the funnel's mouth corridor (within 300 m of the centreline, under 450 m above the ground) enters it; flying out of the far end or climbing 2 km above the rim leaves it. Speed, heading and controls carry over, covered by a one-second dust flash. Collision is a height field generated from the kit's meshes. Skimming walls, floor and bridges refills turbo. In the campaign the Trench has four drone swarms, a raider pair that chases along the canyon, and four gun platforms on the rim that see a ship above the rim within 6 km and cannot see or hit one below it; story contract 4 (Strike at Kesh) targets the platform at the far end and is won from below the rim. The Crossing counts distance along the Trench. The Atlas has a twelfth view, inside the canyon.
  - Step 38's storm tower models are in the pack. The game does not place them yet: step 39 (the Storm Deck zone) does.
- Known limits: gunfire is far louder than everything else and distorts. A held pulse laser peaks at +6.8 dBFS, more than twice what a browser can play, and turbo and the laser together at +8.9 dBFS. Game ticket hooray-r-zbo.105 lowers the mix; until then the Effects volume in the settings turns it down. Resuming a flight in the middle of the Smelter fight starts the fight again at full strength. Drones are not stopped by the Graveyard's wrecks: they can fly through a hull. A player with a save from an older build sees How to play once, over the carrier screen. A ship that turns back into the carrier's lights in the middle of a flight is docked by them. New with the Trench: no save point is taken inside it, so a flight resumed after closing the tab there starts from the last one in the rings. Nothing on the HUD points at the Trench's entrance; the glowing funnel on the moon is the only mark. The Trench's walls are flatter than the approved mockup's terraces, its rigs read dark and its lamps do not light the rock; game ticket hooray-r-zbo.114 is the second look pass.
- What does not exist yet: the Storm Deck (step 39, being built when this was exported).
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

- Pack: `index.pck`, **14,390,340 bytes**.
- SHA-256: `a6a3e63fb2c5f1f527e53ec4abe8d42381a69a661af8fcd0be474dc87913296a`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys. The first steps the Atlas through its 12 views, the Trench's among them.
- **Game unit and integration tests:** 1,119 of 1,119 passed on this commit (598 unit, 521 integration). They include the Trench pilot flying the 40 km at cruise on three seeds without touching anything, the Kesh strike pilot winning story contract 4 from below the rim, entering and leaving the zone with speed and heading kept, and the collision table within 5 m of the kit's meshes.
- **Sound, measured in Chromium** on this exact pack, by tapping what the game sends to the speakers: silent before the first input (the status line reads `audio=blocked`), then the calm music at the title peaks at -10 dBFS and averages -20 dBFS. In a free flight in a Sliver: cruising averages -16 dBFS; turbo held averages -13 dBFS with peaks at -0.1 dBFS; the pulse laser held for 5 seconds averages -5 dBFS with peaks at +6.8 dBFS; turbo and the laser together peak at +8.9 dBFS. Anything over 0 dBFS is clipped by the browser, so held gunfire is distorted, as in the last build (which measured +7.4 and +8.4 dBFS; the sound code is the same, and the peaks move a little from run to run). After V: silence. A reload while muted stays silent after the first input, and V brings the sound back.
- **Older saves:** a contract flight left open in the build this replaces (`f8125195`), with bought ships, weapons and upgrades, loads in this exact pack, offers RESUME FLIGHT and resumes.
- **The icon in the export:** `index.html` links `index.icon.png` (256x256) and `index.apple-touch-icon.png` (180x180), unchanged from the last build.
- **The new places in a browser:** the Atlas's Kesh and Kesh Trench views draw with no errors (they are the post's two new pictures). Story contract 4, started 3 km from its gun platform, runs for 15 seconds with two enemies and no errors.
- **Staged copy:** the site was built and served from its `dist` folder on a local port. A touch flight at 440x956 and at 956x440 launched, docked by flying into the lights and banked, with no errors. Inside the game page the touch stick steers in both orientations. The game page, the games list and the post load at desktop, phone and phone-landscape sizes with no errors, no broken pictures and no sideways overflow. The icon checks and the full-screen checks pass.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** nobody, person or script, has flown into the Trench in a browser. Finding the funnel, the dive through it, the flight between the walls and the way out are covered by the game's own tests of its simulation, not by a flight through the page. Also unverified: frame rate in the Trench on a physical phone, the zone change's dust flash in motion, and how the walls look to a person beside the mockup. Carried over from the last build: nobody has flown the docking at the lights by hand or heard the sound (the levels above are measurements); how the settings read at 150% text on a real phone, the left-handed layout and the GUN button under a thumb, key rebinding with a real gamepad, the export and import of a save through a phone's clipboard, sound and the Home Screen icon on an iPhone, how either mouse stick feels in a hand, and how hard a drone fight is for a person.
