# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commits: `71f42b0` (hooray_games PR #153, the finished step 21 of a 44-step build) with `d23b72c` (PR #155, the touch stick fix) merged into it. The merge had no conflicts. Merging the same two commits gives the same files.
- What works in this build: flight in two modes (Assisted, and Realistic with momentum, reverse thrusters and a stop), turbo and its refill by skimming rocks, nonstop turbo, shields and hull, the pulse laser with its heat, targeting, locks and seeker missiles with their trails, enemy drones and raiders with a title-screen switch that turns enemies off, the lock and missile warnings with their beep, breaking rock and ice, pickups, the four ships with their paint, the on-screen list of keys, the touch stick (now steering for any finger, and at a press on a side of its ring), the Shakedown (three gates, three drones or three buoys, and a training buoy that fires dummy missiles), the Crossing (675 km) and the Atlas.
- What does not exist yet: a choice of weapons (the beam lance, the mass driver, swarm rockets and torpedoes exist but no menu fits them), the ace (its model is in the pack but nothing uses it), the gunboat, the gun platform, the Smelter, contracts, sound beyond the warning beep, a settings screen, and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
- Project: `games/ringfall/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: the project's `Web` preset, as a release export, on the Compatibility renderer.
- Source acquisition: exported from a clean checkout of that merge with the steps below. The game's own browser tests then ran against this exact file.

## Reproduction

From `games/ringfall/game` in a clean checkout of the first pinned commit with the second merged in, with Godot 4.7.2 and matching templates:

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

- Pack: `index.pck`, **3,479,752 bytes**.
- SHA-256: `1f84ee73722c739e29c1a52b10e50e38ef938b5a2a2796384aeba81ace7aa97e`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** 482 of 482 passed on the merged checkout this pack was exported from.
- **Staged copy:** opened from the site's own files in Chromium on a desktop GPU (NVIDIA GB10) at 1280x860, 440x956 and 956x440, with no errors. On both phone sizes the touch stick turned the ship right, left, up and down inside the game page, with a finger the browser numbers below zero. The step 21 build without the stick fix was flown through its drone fight with three ships at 16.7 ms a frame.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
