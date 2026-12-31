# Night Heron web export (early build)

Night Heron is an original game: its own hero, weapons, arena and names. The name is a
working name.

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `f624dd2798aee1add749246c7856682645970678` on hooray_games branch `hooray-r-h5b/nightheron-combos-ninpo` (game pull request #227, open when this was staged). The pack below was exported from that tree; only two test counts in its README were changed after the export.
- Project: `games/nightheron/game`.
- What this build holds: a third-person sandbox on one deck, against sparring dummies that come in waves, five at a time, at most two attacking at once; each glows red before it strikes. Three weapons: a sword, a staff and a heavy blade.
- Changed since the first build (`d65397d5`, site pull request #163), all of it asked for by the owner after playing that one:
  - **Buttons.** Quick and Heavy are separate. A phone has six rings: Quick, Heavy, Jump, Block, Star and Ninpo. Block is held and no longer automatic; Block and a direction rolls.
  - **Combos.** Hammer, Bill thrust, Updraft and Full circle on the ground; Air cuts, Plunge, Skim (up to three in one time in the air, cannot be hit) and Stoop in the air. The pause screen on a phone and the H panel on a computer list them.
  - **Stars are unlimited; ninpo is limited.** Fire, Wind, Earth and Water on three charges, each a 2.4 s cast in which nothing can hurt him.
  - **Drops.** A beaten dummy leaves a health orb 18 times in 100 and a ninpo charge 12 times in 100.
  - 20 new animations for the hero and the dummy.
  - Silent, as before: the game has no audio.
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

- Pack: `index.pck`, **3,125,840 bytes**.
- SHA-256: `e8674269b2c6717ec586159da26651780c53827170490c76e52855eba61e66bc`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/night-heron/`.
- The icons under `/assets/images/games/icons/night-heron/` are cut from a Blender render of the hero's helmet.
- The catalogue cover, `/assets/images/games/night-heron.jpg`, is cut from the phone journey's `ninpo_water` capture of this pack, left of the buttons.

## Verification and scope

All of it ran on the game files of the pinned commit, drawn on the NVIDIA GB10.

- **Game suites** (`tools/test.sh`, GdUnit4 on Vulkan): **372 test cases, 0 errors, 0 failures**.
- **Browser journeys** (`tools/web_test.sh`, Playwright in Chromium, WebGL through ANGLE on the NVIDIA card) against this pack: **14 passed**. They play the launch, the follow, the air cuts and the Plunge as one string, three Skims in a row, a roll out of a block, all four ninpo and a drop picked up.
- **The controls stay off the picture.** The journeys fail if a control or a HUD part is inside the middle of the screen: in landscape 22 % to 78 % of the width, from 18 % of the height down; upright the full width, 12 % to 70 % of the height.
- **Speed in the browser here:** 16.66 ms a frame at the 60 Hz cap in a fight on the 956 x 440 page (3D drawn at 1600 x 736), and the same through a ninpo cast. One frame of about 0.17 s was seen right after the page starts.
- **Not tested:** a real phone, Safari, the real safe-area insets of an iPhone, a gamepad in the browser. The phone in the journeys is Chromium with a phone's screen, touch and coarse pointer. Nobody has played this build by hand.
- **Known rough edges:** ninpo charges come back only from drops, so there can be a long dry spell; a star cannot hit a launched dummy; at the deck's edge the camera stands among the reeds; the deck far from a lantern is dark; on touch the camera always steers itself.
