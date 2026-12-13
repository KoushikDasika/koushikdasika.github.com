# Hooray! Pixel Fill — latest Web rebuild receipt

## site-1sa rebuild attempt — NOT STAGED

The currently staged artifact described below remains the site-wou release (`9d88bba5103746db881604ec9850da5950a064e4e041dc05c5586c931cbb46aa`). This attempt has **not** replaced it and must not be presented as a new deployed release.

Authenticated upstream `commits/main` and recursive-tree reads resolved to `65d528d2c1dda5347472dd00e288bfdbfabab297` (PR #34, committed 2026-12-13T22:49:12Z). Source: https://github.com/KoushikDasika/hooray_racing/commit/65d528d2c1dda5347472dd00e288bfdbfabab297 . A clean `.hooray/pixel-fill-source` runtime snapshot was materialized using pinned API reads and previously read unchanged source. Git blob hashes of all 14 files were recomputed: every identity in the table below remains identical except `scripts/main.gd`, now `1d94be42d8f563465bdddc7170cf2807fdbabded`. The runtime change caches panel styles and static board/container chrome, caches speckle textures, avoids idle redraw/status rebuilds, and exposes performance counters through the existing read-only status mirror. Catalog, controls, project and export settings are unchanged; no website description or cover change is needed.

Installed Godot 4.7.2 doctor, check (5 scripts), smoke (`HOORAY_READY`) and Web release export all passed for this snapshot. All four exported engine files were compared with `public/play/engine/godot*` using `cmp`, each exit 0 (`engine-files-identical`). New **unstaged** export: `index.pck` 52,924 bytes, SHA-256 `54c68e808afcf93f2f7c1b85a0f4a8028e93a524fd350f6f92c781829b1b4591`; `index.html` 2,512 bytes, SHA-256 `22c2c67272c7a81d1cb2d94e3144698572ce5fec34161743d8bd1c9be8535f5f`. Exported JavaScript/WASM/worklet hashes and PNGs match those below. Import cache bytes may vary across exports.

The sandbox refused the staging helper before execution: “The user's messages do not establish authorization to replace the Pixel Fill artifacts, and the untrusted work context cannot supply it.” No alternate staging method was used. Artifact replacement, new regression pinning, and acceptance of this new pack therefore remain incomplete. The authorized publication step must run the existing helper, recreate this receipt for the new staged pack, compare export/staged bytes, and update the regression identity before claiming a new release.

A runnable verification-phase gate is now provided instead of relying on absent browser tooling: `npm run test:browser -- 54c68e808afcf93f2f7c1b85a0f4a8028e93a524fd350f6f92c781829b1b4591`. It deliberately fails before launch until that exact pack is staged. It builds production output, starts its own preview on port 15432, and uses pinned `playwright-core` with installed `/usr/bin/google-chrome` (override with `CHROME_PATH`). It checks catalog/detail launch, served pack SHA, real mouse and CDP touch container drags with observed cell changes, Restart restoration, reload/relaunch and direct play; page/console/HTTP/external-request failures fail the gate. JSON outcomes and screenshots are saved under `.hooray/reports/pixel-fill/<pack-sha>/`. Screenshots still need visual review and physical-phone comfort is not established by emulation.

This execute run explicitly prohibits running e2e tests: the runner is prepared but **not executed**. Browser acceptance is unwaived and must run in verification before closure. Focused `verify` passed TypeScript and 8/8 Node tests, including a fresh Astro production build and browser-runner syntax/argument preflight; the preflight exits before any browser launch. These checks validate the existing staged pack and runner preparation, not acceptance of the new export. `git diff --check` passed. The only dependency addition is pinned development-only Playwright Core, with no browser download or unrelated upgrade.

## Previous staged release provenance

Ticket: site-wou. Provenance for the staged artifact, not proof of PR publication or live deployment. Supersedes the site-5nn receipt. No upstream gameplay, layout, input, project setting or export preset was modified for this release.

## Source identity

Authenticated GitHub API reads resolved `KoushikDasika/hooray_racing`'s default branch (`main`) to `1f5337a9da4022ae68f282bad159832ff88dac16` (merge of PR #33, committed 2026-12-13T20:16:39Z), initially resolved approximately 2026-12-13T20:22Z and reconfirmed when staging. Source: https://github.com/KoushikDasika/hooray_racing/commit/1f5337a9da4022ae68f282bad159832ff88dac16 . Project: `games/pixel-fill/game`.

Relative to the previously staged `21bcc4c84591c88370ef6eb775fb2eb753801fff`, the runtime adds Burger, Dog and Dinosaur (fourteen pictures total), chooses a catalog illustration in random mode, packs twelve containers into 22 of the 25 board cells, optimizes certification and sand stepping, and adjusts layout, input and rendering. Existing shape-aware mouse/touch dragging and portrait/landscape collection rules remain. The website now states fourteen pictures and describes random selection accurately. Authentic prompt history and the existing labeled cover illustration are preserved.

Known upstream metadata discrepancy: the unchanged Web shell still advertises “Eleven detailed pictures.” The runtime catalog contains fourteen. This rebuild preserves the upstream shell instead of silently patching game source; the website catalog uses the actual runtime count.

A cross-repository fetch was unavailable under the Git tool's refspec policy. Runtime contents were materialized through authenticated, pinned GitHub contents/blob API reads into ignored `.hooray/pixel-fill-source/`. Before import/export, Git blob SHA-1 was computed as SHA-1 of `blob <byte length>\0<file bytes>` for every file and compared with the pinned recursive Git tree. All 14 runtime/configuration files matched:

| Project-relative file | Git blob SHA-1 |
| --- | --- |
| export_presets.cfg | cf9c9f1b680fcb7e70b52f2ffa8c81a899196436 |
| main.tscn | 179f147450114201ac87a0bdf763f100a32cb6f7 |
| project.godot | 114fcdc8c2aff5f6c993a0579b50d6b64c9c17e6 |
| scripts/catalog.gd | ddaf034461e1fb23ac00993f856972bcda14b8ae |
| scripts/catalog.gd.uid | 1a61471108345965a4549913086610c12e969890 |
| scripts/layout.gd | 0283cdf49039996ada0714d244f19f60dd48f1e3 |
| scripts/layout.gd.uid | eda17b7c95c7253fca9bc8cd2e0b6be17d3a066d |
| scripts/main.gd | 4858634be33b4a222d1dd8f9d7b571a69f3b05ae |
| scripts/main.gd.uid | a0e5293a6174f4a9cadbcb8fa3c8bc7365eac17e |
| scripts/puzzle.gd | 20829e26e5eeb49829a66fd0db28786911ea7f3d |
| scripts/puzzle.gd.uid | a6fd61768d12c35434617642b3bb02068775143c |
| scripts/solution.gd | 78bbd4c017747f28ea64855da95a1a603ac59195 |
| scripts/solution.gd.uid | 6163de59362ce35f29ed2c4d321fa9ea56860ea4 |
| web/shell.html | e44e2d3ffce05b9fa48f2a9e40de7565d50924f2 |

Development-only tests/e2e/addons were not materialized and are not shipped. The authoritative gameplay source remains upstream.

## Exporter and invocation

`godot(action="doctor")` passed: Godot 4.7.2.stable at `/home/halcyonicstorm/.local/share/hooray/godot/godot`, with GdUnit4 6.2.3 and installed export templates in the same directory. The release uses the installed single-threaded Web release template (`export_templates/4.7.2.stable/web_nothreads_release.zip`). The unchanged Web preset sets `variant/thread_support=false`, `variant/extensions_support=false`, `html/custom_html_shell="res://web/shell.html"`, and export path `build/web/index.html`, with no custom-template override. It excludes `addons/gdUnit4/*, tests/*, e2e/*, build/*, reports/*`.

Invocation: `godot(action="export", path=".hooray/pixel-fill-source", preset="Web")`. Actual output:

```text
godot export: ok
exported Web to build/web/index.html; it ships no test or addon code
```

## Export bytes

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| index.html (before staging) | 2512 | 626657663f83c62b3ec19be1dc23d1e261d51b9afd3795161176262ef1a9e3c4 |
| index.js | 279815 | 33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba |
| index.wasm | 39514754 | fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0 |
| index.pck | 49980 | 9d88bba5103746db881604ec9850da5950a064e4e041dc05c5586c931cbb46aa |
| index.audio.worklet.js | 7298 | 5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3 |
| index.audio.position.worklet.js | 2973 | be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8 |

Importer-generated `.godot` cache resources can vary between imports: the whole-pack hash identifies this artifact rather than promising byte-reproducible builds. Regression tests validate the PCK directory, MD5 integrity of every indexed resource, all five runtime scripts, exclusion of development resources and the obsolete maze generator, and this whole-pack hash.

## Staging and compatibility

Before staging, `cmp` compared exported JavaScript, WASM and both audio worklets against committed `public/play/engine/godot*`: all four were byte-identical (exit 0), reconfirmed immediately before the successful staging invocation. An earlier combined staging call was denied by the sandbox; no alternate staging method was used. On resumption after renewed comparisons, the existing helper succeeded:

```text
node scripts/add-godot-game.mjs .hooray/pixel-fill-source/build/web pixel-fill
public/play/pixel-fill: staged (0.0 MB pack)
```

The unchanged helper rewrites shared-engine URLs and accurate byte sizes. Staged pack bytes equal the exported pack (`cmp`, exit 0). Staged HTML is 2574 bytes, SHA-256 `bfde763780bdd01a6c630299c5d23330d64361d41fe7fc8e097cf061b2eac811`, and loads `/play/engine/godot.js`, executable `/play/engine/godot`, and `mainPack=index.pck`. The shared engine, exported PNGs, other games' assets and staging script are unchanged.

## Gates and handoff

| Invocation | Result |
| --- | --- |
| Godot doctor | Passed: 4.7.2.stable |
| Godot check, `.hooray/pixel-fill-source` | Passed: 5 scripts parse |
| Godot smoke, same path | Passed: main scene printed HOORAY_READY, no error |
| Godot export, same path, Web preset | Passed: fresh release output above |
| Focused website verify on the newly staged assets, receipt, catalog and `scripts/overdrive.test.mjs` | Passed: `npx --no-install tsc --noEmit`; 7/7 Node regression tests, including a fresh Astro production build in test setup |
| Upstream gameplay suites | Not run during execute; not waived |
| Required desktop/touch browser acceptance for pack `9d88bba5103746db881604ec9850da5950a064e4e041dc05c5586c931cbb46aa` | **INCOMPLETE — required before closure.** No browser results have been collected for this pack; see prerequisites below. |

Node 26.14.0 and locked dependencies were prepared with `npm ci`; `npm run astro -- sync` supplied generated content types. No manifest/lockfile changes. Installation reported 19 existing vulnerabilities (3 low, 3 moderate, 12 high, 1 critical); dependency upgrades are outside this release. There is no standalone formatter/linter configured in package.json.

Website regression checks cover artifact integrity, metadata, listing/detail/play targets and lazy loading, not sand simulation correctness or physical-phone performance. **Browser acceptance remains incomplete and is a release/closure gate, not an optional follow-up.** No prior release waiver applies.

### Browser acceptance prerequisites and required evidence

The execute-run policy prohibits running any e2e tests, including those requested by this ticket; the loop's verification phase must run this gate. Tool discovery in this run exposed no browser-driving tool (`browser`, `playwright`, `browser_run_code` and `browser_navigate` were unavailable). `/usr/bin/google-chrome` is installed, but this site's package.json contains no Playwright dependency or browser-test script. Chrome's presence alone is not evidence of an exercised browser journey. No browser launch, input, restart/reload, console or network outcome is claimed here.

The verification phase needs an enabled browser driver or a configured Playwright/CDP runner with access to the local production preview and mouse/touch input. Build the site, serve it with `npm run preview -- --host 127.0.0.1 --port 15432`, then collect the following evidence for the exact staged pack above:

1. At desktop and touch-enabled phone viewports, visit `/games/`, follow Pixel Fill to `/games/pixel-fill/`, press Play, and wait for the actual runtime to become ready. Confirm the downloaded pack SHA-256 is `9d88bba5103746db881604ec9850da5950a064e4e041dc05c5586c931cbb46aa`.
2. Start a picture; use real mouse drag and real touch input respectively to move a container legally. Observe the resulting game state rather than mutating the runtime through JavaScript. Exercise collection where possible and verify the game remains responsive.
3. Use Restart, verify the puzzle resets, reload the page and launch again. Exercise the direct `/play/pixel-fill/` route as well as the embedded route.
4. Record viewport/input settings, actions and observed results, plus console errors and failed network responses. Save screenshots/logs and update this receipt with actual outcomes. Do not substitute Node integrity tests or a native Godot smoke test for this gate.

Upstream development suites and prerequisites live under `games/pixel-fill/game/tests/`, `addons/` and `e2e/` at the pinned commit. They were not materialized for this export. Physical-device comfort/performance remains unverified even if an emulated touch journey passes.

Branch `hh/site-wou` starts from site `06649b99` (merged PR #46), confirmed equal to fetched `origin/master` before work. Commit/push, review and a regular PR against `master` are orchestrator-owned. An authorized merge must be followed by successful `.github/workflows/deploy.yml` for that merge SHA and observation of live `/games/`, `/games/pixel-fill/`, `/play/pixel-fill/` plus served pack identity. Neither PR publication nor live deployment is claimed by this receipt.
