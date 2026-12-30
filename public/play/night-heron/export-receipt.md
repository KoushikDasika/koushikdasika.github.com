# Night Heron web export (early build)

Night Heron is an original game: its own hero, weapons, arena and names. The name is a
working name.

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `d65397d5d32a6bd98516a256e445862aee3fb0e4` on hooray_games branch `hooray-r-m41/nightheron-web` (game pull request #226, open when this was staged). The pack below was exported from that tree.
- Project: `games/nightheron/game`.
- What this build holds: a third-person sandbox on one deck. The hero runs, jumps twice, dashes, swings a three-hit combo and a heavy blow with three weapons (a sword, a staff and a heavy blade) and throws stars. Sparring dummies come in waves, five on the deck at a time, at most two attacking at once; each glows red before it strikes.
  - He blocks a blow from the front by himself (the owner asked: "Maybe have the character block by default"). A phone has no Block button.
  - Touch controls: a stick that appears under the left thumb, four outlined rings in the bottom-right corner (attack, dodge, jump, star) and one pause ring. The weapon changes with a tap on its name. The camera follows and turns to the nearest dummy by itself; a drag on the picture turns it by hand. The owner asked: "Make sure the visuals arent blocked by the controls. Keep the controls simple".
  - Silent: the game has no audio.
  - The browser build ships lighter models than the desktop game (hero 32,000 triangles, dummy 11,000).
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: the project's `Web` preset, as a release export (GL Compatibility, no threads, no GDExtensions). Its `exclude_filter` keeps `addons/gdUnit4/`, `tests/`, `e2e/`, `build/`, `reports/`, `tools/` and the full-size models out of the pack.

## Reproduction

From `games/nightheron/game` in a checkout of the pinned commit, with the Godot 4.7.2 toolchain and its templates:

```sh
tools/export_web.sh        # writes build/web; stops unless Godot drew on the NVIDIA GPU
```

Godot web exports are not byte-reproducible, so a new export gives a pack of the same content with a different hash.

`index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` of this export were byte-identical to their `public/play/engine/godot.*` counterparts, so the shared engine is unchanged. Then:

```sh
node scripts/add-godot-game.mjs <export-directory> night-heron
```

## Artifact

- Pack: `index.pck`, **2,673,932 bytes**.
- SHA-256: `517fd103b8efe43ebd9556cda87418983a290db003af70fbff8303c81e33b7df`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/night-heron/`.
- The icons under `/assets/images/games/icons/night-heron/` are cut from a Blender render of the hero's helmet.
- The catalogue cover, `/assets/images/games/night-heron.jpg`, is cut from the phone journey's `landscape_fight` capture of this pack, between the stick and the buttons.

## Verification and scope

All of it ran on the tree of the pinned commit, drawn on the NVIDIA GB10.

- **Game unit and integration suites** (`tools/test.sh`, GdUnit4 on Vulkan): **236 test cases, 0 errors, 0 failures**.
- **Browser journeys** (`tools/web_test.sh`, Playwright in Chromium, WebGL through ANGLE on the NVIDIA card) against this pack: **9 passed**. They cover a phone in landscape (956 x 440) and upright (440 x 956), a laptop with a touch screen, and a desktop with keyboard and mouse.
- **The controls stay off the picture.** The journeys record every control and HUD part and fail if one is inside the middle of the screen: in landscape 22 % to 78 % of the width, from 18 % of the height down; upright the full width, 12 % to 70 % of the height. Both records had no fault.
- **Speed in the browser here:** 16.66 ms a frame at the 60 Hz cap in a fight on the 956 x 440 page (3D drawn at 1600 x 736).
- **Not tested:** a real phone, Safari, the real safe-area insets of an iPhone, a gamepad in the browser. The phone in the journeys is Chromium with a phone's screen, touch and coarse pointer. Nobody has played this build by hand.
- **Known rough edges:** at the deck's edge the camera stands among the reeds; the deck far from a lantern is dark; on touch the camera always steers itself; the thrown star is hard to see; feet can slide in the run.
