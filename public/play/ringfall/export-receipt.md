# Hooray Ringfall web export (early build)

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `14766da`, on hooray_games branch `hh/hooray-r-zbo.16`: the third round of step 16 of a 44-step build. PRs #142 and #145 merged the first two rounds. This round is still being worked on, so the commit is not on GitHub yet.
- What works in this build: flight, turbo and its refill by skimming rocks, nonstop turbo, shields and hull, the pulse laser with its heat, breaking rock and ice, pickups, the four ships with their paint, the on-screen list of keys, the Shakedown (three gates and three buoys), the Crossing (675 km) and the Atlas (all 11 regions).
- Known fault: the pulse laser's shots are too faint to see well. The next build changes them.
- What does not exist yet: missiles and a choice of guns (the beam lance and the mass driver exist but no menu fits them), enemies, contracts, sound, a settings screen, and the scenery of the Graveyard, Kesh Trench, the Forge and the Storm Deck.
- Project: `games/ringfall/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: the project's `Web` preset, as a release export, on the Compatibility renderer.
- Source acquisition: the pack below is the exact file the game's own browser tests ran against at that commit.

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

- Pack: `index.pck`, **2,990,280 bytes**.
- SHA-256: `4772e78cdb2bccc87ea8cada41106c4dadb3240e1187ff1458d0bd4a9fd58de2`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/ringfall/`.
- The catalogue cover, `/assets/images/games/ringfall.jpg`, is a crop of a screenshot of the first early build (`0308656`) in the Outer Ring.

## Verification and scope

- **Game browser tests:** the game's own Playwright suite passed against this exact pack, 3 of 3 journeys.
- **Game unit and integration tests:** passed at the same commit.
- **Staged copy:** flown from the site's own files in Chromium on a desktop GPU (NVIDIA GB10) at 1600x900, through the rock ring and firing with all four ships, with no console errors and no failed requests while firing. Frame time was 16.7 to 17.4 ms with up to 1,800 rocks drawn.
- **Website:** see the pull request for `npm test` and `npm run build`.
- **Not verified:** frame rate, thumb comfort and feel on a physical phone.
