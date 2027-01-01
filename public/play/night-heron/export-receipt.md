# Night Heron web export (early build)

Night Heron is an original game: its own hero, weapons, arena and names. The name is a
working name.

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_games
- Source commit: `72790012943ec622c373ca947843198727f365cb` on hooray_games branch `main` (game pull requests #229, #230, #231 and #232 merged). The pack below was exported from that tree.
- Project: `games/nightheron/game`.
- What this build holds: a third-person sandbox on one deck, against sparring dummies that come in waves, five at a time, at most two attacking at once; each glows red before it strikes. Three weapons: a sword, a staff and a heavy blade.
- Changed since the second build (`f624dd27`, site pull request #164), all of it asked for by the owner after playing that one:
  - **A direction pad you can see.** It is always drawn, bottom-left, with four arrows; it comes to a thumb put down anywhere on the left and glides home after.
  - **The pause screen has choices.** Resume, Restart, Controls, the three weapons and the four ninpo with the charges left. The controls and the move list are on a second page.
  - **Drops you can see.** 35 in 100 beaten dummies leave an orb, and never more than three in a row leave none. It bursts out onto the deck under a beam of light, cannot be taken for its first 0.9 s, stays 20 s, and a word shows what it gave.
- In the pack but not in play yet: two open-source add-ons for the coming steps (Phantom Camera 0.12.1.1 and Beehave 2.9.3, licences below) and the bo staff's 17 new animations. The staff still swings as it did in the second build.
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

- Pack: `index.pck`, **3,781,556 bytes**.
- SHA-256: `1f9f22e1d1d5c569d8b52be044a1de37cbd2b874a578cebb3d1d83d330a0cf85`.
- Engine executable URL: `/play/engine/godot`; main pack `index.pck`, relative to `/play/night-heron/`.
- The icons under `/assets/images/games/icons/night-heron/` are cut from a Blender render of the hero's helmet.
- The catalogue cover, `/assets/images/games/night-heron.jpg`, is the one from the second build, cut from its phone journey's `ninpo_water` capture.

## Verification and scope

All of it ran on the game files of the pinned commit, drawn on the NVIDIA GB10.

- **Game suites** (`tools/test.sh`, GdUnit4 on Vulkan): **426 test cases, 0 errors, 0 failures**.
- **Browser journeys** (`tools/web_test.sh`, Playwright in Chromium, WebGL through ANGLE on the NVIDIA card) against this pack: **13 of 14 passed in the full run**. The one that failed counts new graphics objects through a long fight and wants the middle window of six nearly flat (at most 0.01 a frame); it read 0.0143. Played twice more by itself it passed both times. All three runs made about the same number in all (58 to 65 buffers, 152 to 171 vertex arrays) and ended in windows with none, so these are things made once, late, and not a leak.
- **The controls stay off the picture.** The journeys fail if a control or a HUD part is inside the middle of the screen: in landscape 22 % to 78 % of the width, from 18 % of the height down; upright the full width, 12 % to 70 % of the height.
- **Speed in the browser here:** 16.66 ms a frame at the 60 Hz cap in a fight on the 956 x 440 page (3D drawn at 1600 x 736), and the same through a ninpo cast. Its first frame took 1.2 s and its second 0.13 s, right after the page starts; one later frame took 0.07 s.
- **Not tested:** a real phone, Safari, the real safe-area insets of an iPhone, a gamepad in the browser. The phone in the journeys is Chromium with a phone's screen, touch and coarse pointer. Nobody has played this build by hand.
- **Known rough edges:** the staff still swings like a long sword; ninpo charges come back only from drops; a star cannot hit a launched dummy; at the deck's edge the camera stands among the reeds; the deck far from a lantern is dark; on touch the camera always steers itself.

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
