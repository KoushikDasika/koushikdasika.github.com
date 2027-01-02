# Night Heron web export (early build)

Night Heron is an original game: its own hero, weapons, arena and names. The name is a
working name.

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `517aab57c7178c10f9ed162b8bb396806e701bd5` on hooray_games `main` (game pull requests #249 to #258). The pack was exported from commit `382c0a655`, whose files are the same, file for file.
- Project: `games/nightheron/game`.
- What this build holds: a third-person ninja game that opens in its first level, a road of 196 m through a bamboo grove, a garden with a bridge, a gate and court, and a castle. Five fights stand on it, one after another: soldiers, a captain at the gate, and the boss's stand-in in the castle's court. The sparring deck of the earlier builds, with its endless waves, is a choice on the pause screen.
- Changed since the ninth build (`9209cf5d`, site pull request #172):
  - **The enemies are soldiers now**, and **a captain bars the gate**. He blocks, has three blows of his own, each with its own glow, calls two soldiers at half his health, and has a hidden guard that must be broken before he can be hurt.
  - **The boss's court is a castle**: a court 50 m across inside a rampart, under a five-storey keep, with nothing between the camera and the fight. The boss himself is still a large sparring dummy standing in; his own fight comes next.
  - **Three new ultimates with nothing in common**: Thousand Plumes, Reedstorm and Millstone.
  - **He no longer slides when he attacks**: with no enemy in reach he strikes where he stands, and a step in is a leap.
  - **Behind the start of the level** stand a shut gate, plaster walls and bamboo, where the ground used to end in a bare edge.
  - **The bridge keeps its rails** when he is on it.
  - **Block is as big as Quick and Heavy** on a phone, and the buttons have a dark disc behind them, so they read on pale ground.
  - **Fewer freezes**: everything a fight needs is drawn once while the game loads. With the soldiers the worst frame was 0.31 s before that and about 0.03 s after.
  - **A new icon**: his head against the full moon.
  - The pack also holds the houses, stalls, steps and red gates of the next part of the level. They are not placed in it yet. The game has no audio.
  - The browser build ships lighter models than the desktop game (hero 32,000 triangles), half the bamboo and blossom, and leaves every full-size model out.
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

- Pack: `index.pck`, **28,933,756 bytes**.
- SHA-256: `ab65bc30874d497d2c4feecf531270e45057479632a450a20678c031fe518c57`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/night-heron/`.
- The icons under `/assets/images/games/icons/night-heron/` are cut from `games/nightheron/concepts/render_icon.py`, a Blender render of the hero's head against the moon. The apple-touch-icon is also served at the site's root, where an iPhone looks for it.
- The catalogue cover, `/assets/images/games/night-heron.jpg`, is cut from an earlier build's phone journey (`level_bamboo`, the key picture of the grove).

## Verification and scope

All of it ran on the game files of the pinned commit, drawn on the NVIDIA GB10.

- **Game suites** (GdUnit4 on Vulkan): **all 711 test cases pass**.
- **Browser journeys** (`tools/web_test.sh`, Playwright in Chromium, WebGL through ANGLE on the NVIDIA card) against this pack: **21 of 22 passed in the full run**. The one that failed measures the frame time of the captain's fight: 32.6 ms a frame, while other test runs shared the graphics card. Played again on the same pack, twice, it passed both times.
- **The controls stay off the picture.** The journeys fail if a control or a HUD part is inside the middle of the screen: in landscape 22 % to 78 % of the width, from 18 % of the height down; upright the full width, 12 % to 70 % of the height.
- **Speed in the browser here:** 16.66 to 17.51 ms a frame at the 60 Hz cap in the level's four places, standing and in a fight, with one frame of 0.09 s in the court's fight; on the 956 x 440 page (3D drawn at 1600 x 736), with at most 476,015 triangles.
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
