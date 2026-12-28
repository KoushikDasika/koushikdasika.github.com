# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `f8125195` (hooray_games branch `hh/hooray-r-zbo.41`, pull request #175): `main` at `315d896f`, which holds the finished steps 1 to 36 and step 40 of a 44-step build and docking at the carrier's approach lights (pull request #177), merged with step 41 (settings, the pause menu, how to play), which was in review when this was exported.
- What works in this build: everything in the last build (the sortie loop with launching, docking, banking and pressing on; the save, with the flight in progress resumed; the shop, upgrades and loadouts; the Shakedown, free roam, the Crossing (675 km) and the Atlas; Assisted and Realistic flight; the guns, missiles, enemies, lock warnings and touch controls; Intercept, Courier, Salvage, Strike and Bounty contracts, the briefings, named aces and relay stations; the Blockade, the Smelter fight and the ending; turbo to 2,000 m/s, solid moons, gun switching and the weapon panel; the Graveyard's wrecks; the calmer drones and the sprung mouse stick; sound; the game's own icon). New here: the Forge region, settings and the pause menu, how to play and first-flight hints, and docking at the carrier's lights, each described below.
- Changed since the last build (`f25403b3`):
  - The Forge region (step 35). The Forge moonlet, 4 km across, stands 482.5 km along the map and 6 km beside the lane. It is solid cover. Its wound is a chasm with a marked line through it: the first complete run of a flight fills the turbo tank and pays 900 unbanked salvage. A stream of 9,000 hot chunks, 3 to 25 m across, rises from three vents in the wound and crosses the lane in a band 2 km wide. A hot chunk does 1.5 times the impact damage of cold rock, gives no turbo for a close pass, and always breaks when shot. The seventh campaign contract's platform stands on its own rock 250 m outside the stream.
  - Settings and the pause menu (step 41). SETTINGS is at the title's and the carrier screen's top right and in the pause menu, with six tabs: Flight (nonstop turbo, flight model, aim assist, auto-level), Controls (invert pitch, stick dead zone and sensitivity, the mouse's sensitivity and spring, left-handed touch, and every key and gamepad button), Display (quality, render scale, camera shake, field of view, full screen), Sound (master, music, effects and warnings volumes, and mute), Accessibility (HUD text at 100, 125 or 150%, reduce motion, a high-contrast HUD, shapes as well as colours) and Data (reset progress, export and import the save). Every setting is saved and applies at once. Escape or the touch pause button opens a pause menu: Resume, Settings, How to play, Full screen, Abandon sortie (banks a quarter of the unbanked salvage) and Quit to title (the flight is kept to resume). On touch a GUN button switches guns.
  - How to play and hints (step 41). Seven pages of under 40 words, each with a drawn picture, from the title, the pause menu and the settings screen; they open once by themselves after the first Shakedown. During the Shakedown one hint line shows at a time, until the player has done the thing once.
  - Docking at the carrier's approach lights (pull request #177). A ship that flies in between the carrier's two rows of lights (1.5 km long, caught within 80 m of the line and 60 m above or below it, heading within 45 degrees of the way in) is taken by the autopilot with no button: it brakes the ship, turns it onto the line and flies it into the hangar. At the far end of the lights a ship at the full 2,000 m/s is still caught; closer in it must be slower, and the screen says "Too fast to dock: brake". Relays, and a ship beside the lights, keep the old rule: within 400 m, under 150 m/s, hold Brake for 1 second.
  - Step 36's Kesh Trench kit is in the repository. It is not in the game yet: step 37 places it.
- Known limits: gunfire is far louder than everything else and distorts. A held pulse laser peaks at +7.4 dBFS, more than twice what a browser can play, and held turbo at +0.7 dBFS. Game ticket hooray-r-zbo.105 lowers the mix; until then the Effects volume in the settings turns it down. Resuming a flight in the middle of the Smelter fight starts the fight again at full strength. Drones are not stopped by the Graveyard's wrecks: they can fly through a hull. A player with a save from an older build sees How to play once, over the carrier screen. A ship that turns back into the carrier's lights in the middle of a flight is docked by them.
- What does not exist yet: the scenery of Kesh Trench (step 37, being built when this was exported) and the Storm Deck.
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

- Pack: `index.pck`, **12,657,944 bytes**.
- SHA-256: `31329d2d75ed856145a5c9c97919e0c2f2c43c165a7ecf0868572d8f8d95a09d`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys. They now dock by flying into the lights with no key.
- **Game unit and integration tests:** 1,085 of 1,085 passed on this commit (575 unit, 510 integration).
- **Sound, measured in Chromium** on this exact pack, by tapping what the game sends to the speakers: silent before the first input (the status line reads `audio=blocked`), then the calm music at the title peaks at -10 dBFS and averages -20 dBFS. In a free flight in a Sliver: cruising averages -16 dBFS; turbo held averages -13 dBFS with peaks at +0.7 dBFS; the pulse laser held for 5 seconds averages -5 dBFS with peaks at +7.4 dBFS; turbo and the laser together peak at +8.4 dBFS. Anything over 0 dBFS is clipped by the browser, so held gunfire is distorted. After V: silence. A reload while muted stays silent after the first input, and V brings the sound back. The build this replaces measures the same when tested the same way (laser held: average -5 dBFS, peaks at +7.4 dBFS), so the loud gunfire is not new. The last receipt's figure of +0.2 dBFS for the laser was wrong: that test pressed the brake key, not the fire key.
- **Older saves:** a flight left open in the build this replaces (`f25403b3`), with bought ships, weapons and upgrades, loads and resumes in this exact pack.
- **The icon in the export:** `index.html` links `index.icon.png` (256x256) and `index.apple-touch-icon.png` (180x180), unchanged from the last build.
- **Staged copy:** the site was built and served from its `dist` folder on a local port. A touch flight at 440x956 and at 956x440 launched, docked by flying into the lights and banked, with no errors. Inside the game page the touch stick steers in both orientations. The game page, the games list and the post load at desktop, phone and phone-landscape sizes with no errors, no broken pictures and no sideways overflow. The icon checks and the full-screen checks pass.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** nobody has flown the new docking by hand: whether being caught at speed feels fair, and whether the lights are easy to find, waits on a person. Nobody has heard this build: the levels above are measurements. Also unverified: how the settings read at 150% text on a real phone, the left-handed layout and the GUN button under a thumb, key rebinding with a real gamepad, the export and import of a save through a phone's clipboard, sound and the Home Screen icon on an iPhone, how either mouse stick feels in a hand, how hard a drone fight is for a person, and frame rate on a physical phone.
