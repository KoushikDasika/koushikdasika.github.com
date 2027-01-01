# Night Heron web export (early build)

Night Heron is an original game: its own hero, weapons, arena and names. The name is a
working name.

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `b51d95de80c8c7f84eba007ac4e7cb08f0fd61dc` on hooray_games branch `hooray-r-va6/lighter-web-pack` (game pull request #240, one commit on top of `main` at `61b669534`, where pull requests #235 to #239 are merged). The pack below was exported from that tree.
- Project: `games/nightheron/game`.
- What this build holds: a third-person ninja game that opens in its first level, a road of 151 m through a bamboo grove, a garden with a bridge, a gate and court, and a forecourt before a great hall. Five fights stand on it, one after another. The sparring deck of the earlier builds, with its endless waves, is a choice on the pause screen.
- Changed since the fourth build (`713c712b`, site pull request #167):
  - **The level's road.** Five fights: 6 enemies, 8 enemies, a captain, 10 enemies in three waves, and the boss. Each fight closes a barrier until it is won; the run starts again at the last fight reached after a fall.
  - **It is drawn in plain shapes.** The dressed scenery (bamboo, cherry trees, lanterns, roofs, a full moon) is made and is the next step. The enemies are the sparring dummies, and the captain and the boss are larger dummies standing in for models still to come.
  - The animations of the three ultimates are in the pack but not in play yet.
  - Silent, as before: the game has no audio.
  - The browser build ships lighter models than the desktop game (hero 32,000 triangles, dummy 11,000), and leaves the level's and the soldiers' full-size models out.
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

- Pack: `index.pck`, **7,292,276 bytes**.
- SHA-256: `6c3fd9c64e6104f7e2a79e6c8f100a84bcbd07085a1b36fb8a2b10d1906108ef`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/night-heron/`.
- The icons under `/assets/images/games/icons/night-heron/` are cut from a Blender render of the hero's helmet.
- The catalogue cover, `/assets/images/games/night-heron.jpg`, is the one from the second build, cut from its phone journey's `ninpo_water` capture.

## Verification and scope

All of it ran on the game files of the pinned commit, drawn on the NVIDIA GB10.

- **Game suites** (`tools/test.sh`, GdUnit4 on Vulkan): **509 test cases, 0 errors, 0 failures**.
- **Browser journeys** (`tools/web_test.sh`, Playwright in Chromium, WebGL through ANGLE on the NVIDIA card) against this pack: **19 of 19 passed**.
- **The controls stay off the picture.** The journeys fail if a control or a HUD part is inside the middle of the screen: in landscape 22 % to 78 % of the width, from 18 % of the height down; upright the full width, 12 % to 70 % of the height.
- **Speed in the browser here:** 16.66 to 16.81 ms a frame at the 60 Hz cap in each of the level's four places on the 956 x 440 page (3D drawn at 1600 x 736), and 16.67 ms in a fight on the sparring deck and through a ninpo cast. The longest single frame in the four places was 0.79 s.
- **Not tested:** a real phone, Safari, the real safe-area insets of an iPhone, a gamepad in the browser. The phone in the journeys is Chromium with a phone's screen, touch and coarse pointer. Nobody has played this build by hand.
- **Known rough edges:** with his back to a fight's barrier the camera is pushed up against him; the enemies on the road take three times as many hits as on the sparring deck, which is too many (both are being fixed in the next step); the staff's low end dips a little into the ground in some moves; ninpo charges come back only from drops; a star cannot hit a launched enemy; on touch the camera always steers itself.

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
