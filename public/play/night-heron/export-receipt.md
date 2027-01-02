# Night Heron web export (early build)

Night Heron is an original game: its own hero, weapons, arena and names. The name is a
working name.

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `9209cf5d0fea3e7b2de002171540f1b2bdddd955` on hooray_games branch `hh/hooray-r-va6.4` (game pull request #248, which holds #247 as well, on top of `main` with #246 merged). The pack below was exported from that tree.
- Project: `games/nightheron/game`.
- What this build holds: a third-person ninja game that opens in its first level, a road of 151 m through a bamboo grove, a garden with a bridge, a gate and court, and a forecourt before a great hall. Five fights stand on it, one after another. The sparring deck of the earlier builds, with its endless waves, is a choice on the pause screen.
- Changed since the eighth build (`7f273b1f`, site pull request #171):
  - **Real surfaces in the level**: dirt, cobbles, gravel, plaster, roof tiles, planks, lacquer and paper, from seven sets of CC0 maps by Poly Haven (listed in `games/nightheron/game/assets/textures/level/README.md`). Everything was a plain colour before.
  - **Real surfaces on the hero, the weapons and the figures**, baked in Blender.
  - **Real light**: pools of lantern light, gold mist in the grove and the court, grey mist and reflections on the pond.
  - **The camera stays low behind him** with a wall at his back, and what would hide the fight fades: walls, posts, lanterns, trees, flames.
  - The phone's words have a dark shade behind them.
  - As before, the level's enemies are the sparring dummies, and the captain and the boss are larger dummies standing in. The game has no audio.
  - The browser build ships lighter models than the desktop game (hero 32,000 triangles, dummy 11,000), half the bamboo and blossom, and leaves every full-size model out.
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

- Pack: `index.pck`, **25,985,004 bytes**.
- SHA-256: `03edfa9487b88ddc9ea2205fabc5b314fa6f7f339d12ab221866a9725af454d0`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/night-heron/`.
- The icons under `/assets/images/games/icons/night-heron/` are cut from a Blender render of the hero's helmet.
- The catalogue cover, `/assets/images/games/night-heron.jpg`, is cut from this build's phone journey (`level_bamboo`, the key picture of the grove).

## Verification and scope

All of it ran on the game files of the pinned commit, drawn on the NVIDIA GB10.

- **Game suites** (GdUnit4 on Vulkan, in six processes side by side): **635 test cases, 0 errors, 0 failures**. They ran two commits earlier; only the browser journeys and one line of the project file changed after that.
- **Browser journeys** (`tools/web_test.sh`, Playwright in Chromium, WebGL through ANGLE on the NVIDIA card) against this pack: **19 of 20 passed in the full run**. The last, the frame time in the level's four places, read 18.61 ms in the court's fight against its limit of 18.5; run alone three more times it passed all three.
- **The controls stay off the picture.** The journeys fail if a control or a HUD part is inside the middle of the screen: in landscape 22 % to 78 % of the width, from 18 % of the height down; upright the full width, 12 % to 70 % of the height.
- **Speed in the browser here:** 16.66 to 17.08 ms a frame at the 60 Hz cap in the level's places, standing and in a fight, and 18.5 to 18.6 ms in the court's fight, where one frame takes 0.13 s as the fight starts; on the 956 x 440 page (3D drawn at 1600 x 736), with at most 323,043 triangles; 16.66 to 16.67 ms in a fight on the sparring deck, through a ninpo cast and through an ultimate.
- **Not tested:** a real phone, Safari, the real safe-area insets of an iPhone, a gamepad in the browser. The phone in the journeys is Chromium with a phone's screen, touch and coarse pointer. Nobody has played this build by hand.
- **Known rough edges:** an ultimate's name is gone from the screen before its last hit; on the sparring deck a post can stand between the camera and an ultimate; the staff's low end dips a little into the ground in some moves; ninpo charges come back only from drops; a star cannot hit a launched enemy; on touch the camera always steers itself.

## Third-party notices

Two add-ons ship inside the pack.

### Phantom Camera 0.12.1.1

https://github.com/ramokz/phantom-camera

```text
MIT License

Copyright (c) 2022 Marcus Skov

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Beehave 2.9.3 (with two one-line changes of ours)

https://github.com/bitbrain/beehave

```text
MIT License

Copyright (c) 2023 bitbrain

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
