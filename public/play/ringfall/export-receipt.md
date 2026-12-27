# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `04466415` (hooray_games branch `hh/hooray-r-zbo.28`, PR #163): the finished steps 1 to 28 of a 44-step build, with realistic flight, the reverse thrusters, the touch stick fix, the HUD flicker fix (PR #159) and saved flights. It contains everything on `main` at `6b1c8603`.
- What works in this build: the sortie loop (the carrier's hangar and its menu, the launch, docking, repairs and refills, banking salvage or pressing on at 1.5 times, the sortie summary), a save in the browser (banked salvage, ship, paint, records and flight options, in `localStorage` with a copy in IndexedDB), the flight in progress saved as well and resumed from the title or the hangar, the contract board with Intercept, Courier and Salvage, campaign and free flight, the hangar's shop (the Bulwark and Shade, the beam lance, mass driver, swarm rockets and torpedo, three tiers of each weapon, four upgrades in three levels for each ship) and a loadout for each ship, the Shakedown with its fly home and 100 salvage (10 on a repeat), free roam, the Crossing (675 km) and the Atlas, flight in two modes (Assisted, and Realistic with momentum, reverse thrusters and a stop), turbo and its refill by skimming rocks, nonstop turbo, shields and hull, three guns with their heat, targeting, locks, seeker missiles, swarm rockets and torpedoes with their trails, enemy drones and raiders, which take turns with their missiles, the gunboat (Divide) and the gun platforms (Kesh and the Inner Ring), the lock and missile warnings with their beep, breaking rock and ice, pickups, the four ships with their paint, the on-screen list of keys, and the touch stick. The HUD's arrows, brackets and captions hold their place and fade.
- What does not exist yet: the ace (its model is in the pack but nothing uses it), the Smelter, contracts other than the first three, wrecks in the Salvage contract's wreck field, lighting relay stations (only the carrier's dock is lit), sound beyond the warning beep, a settings screen, and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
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

- Pack: `index.pck`, **5,474,388 bytes**.
- SHA-256: `d3e16790c0841b92c200fadecdb9406bba8d27c67a2dc1f76bb601b71b4dbdd4`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 768 of 768 passed on this game code.
- **The shop:** in this game code at 1280x720 in Chromium on a desktop GPU (NVIDIA GB10), starting with 5,000 salvage: bought the Bulwark, two weapons and four upgrades, fitted one, flew, reloaded the page mid-flight and resumed with the same upgraded hull and shield. The hangar's four tabs were also opened by touch at 440x956, 956x440 and 375x667. No errors.
- **The new weapons:** the beam lance, mass driver, swarm rockets and torpedo were each fitted and fired in the Shakedown.
- **Older saves:** a Bulwark picked on the build that was live before this one is kept, and a flight left open in the Shade on the step 27 build resumes in this exact pack.
- **Staged copy:** opened from the site's own files at 1280x860, 440x956 and 956x440, with no errors.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
