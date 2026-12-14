# Hooray! Pixel Fill — latest Web rebuild receipt

Ticket: site-1sa. This receipt identifies a **staged** release, not a deployed release or a completed browser acceptance gate. Supersedes site-wou's pack. No runtime source, project setting or export preset was modified for website publication.

## Source identity and changes

Authenticated GitHub API `commits/main` reads resolved `KoushikDasika/hooray_racing` main to `65d528d2c1dda5347472dd00e288bfdbfabab297` (PR #34, committed 2026-12-13T22:49:12Z). Source: https://github.com/KoushikDasika/hooray_racing/commit/65d528d2c1dda5347472dd00e288bfdbfabab297 . Project: `games/pixel-fill/game`.

Relative to previously published source `1f5337a9da4022ae68f282bad159832ff88dac16`, only main.gd changes: cached panel styles, static board/container chrome atlas, cached speckle textures, demand-driven redraw/status updates and read-only performance counters. The fourteen-picture catalog, random-mode selection, controls, layout helper, puzzle/solver and project/export settings are unchanged. Website descriptions, controls, authentic prompt history and cover illustration are therefore intentionally unchanged. Upstream's Web shell still says “Eleven detailed pictures”; the runtime has fourteen. The source discrepancy is preserved, not silently patched.

Runtime/configuration files were materialized in ignored `.hooray/pixel-fill-source/` using authenticated pinned API content and previously read unchanged source. Git blob SHA-1 (`blob <byte length>\0<bytes>`) was recomputed for all 14 files and matched against the pinned recursive tree:

| Project-relative file | Git blob SHA-1 |
| --- | --- |
| export_presets.cfg | cf9c9f1b680fcb7e70b52f2ffa8c81a899196436 |
| main.tscn | 179f147450114201ac87a0bdf763f100a32cb6f7 |
| project.godot | 114fcdc8c2aff5f6c993a0579b50d6b64c9c17e6 |
| scripts/catalog.gd | ddaf034461e1fb23ac00993f856972bcda14b8ae |
| scripts/catalog.gd.uid | 1a61471108345965a4549913086610c12e969890 |
| scripts/layout.gd | 0283cdf49039996ada0714d244f19f60dd48f1e3 |
| scripts/layout.gd.uid | eda17b7c95c7253fca9bc8cd2e0b6be17d3a066d |
| scripts/main.gd | 1d94be42d8f563465bdddc7170cf2807fdbabded |
| scripts/main.gd.uid | a0e5293a6174f4a9cadbcb8fa3c8bc7365eac17e |
| scripts/puzzle.gd | 20829e26e5eeb49829a66fd0db28786911ea7f3d |
| scripts/puzzle.gd.uid | a6fd61768d12c35434617642b3bb02068775143c |
| scripts/solution.gd | 78bbd4c017747f28ea64855da95a1a603ac59195 |
| scripts/solution.gd.uid | 6163de59362ce35f29ed2c4d321fa9ea56860ea4 |
| web/shell.html | e44e2d3ffce05b9fa48f2a9e40de7565d50924f2 |

Development-only tests/addons/e2e were not materialized or shipped.

## Exporter and staging

Godot doctor reported 4.7.2.stable with GdUnit4 6.2.3 and installed export templates at `/home/halcyonicstorm/.local/share/hooray/godot`. The unchanged Web preset uses the single-threaded release template (`export_templates/4.7.2.stable/web_nothreads_release.zip`), `variant/thread_support=false`, `variant/extensions_support=false`, `html/custom_html_shell="res://web/shell.html"`, and `build/web/index.html`. It excludes `addons/gdUnit4/*, tests/*, e2e/*, build/*, reports/*`.

`godot(action="export", path=".hooray/pixel-fill-source", preset="Web")` returned:

```text
godot export: ok
exported Web to build/web/index.html; it ships no test or addon code
```

All four exported engine files were compared byte-for-byte with `public/play/engine/godot*`, returning exit 0 (`engine-files-identical`), including immediately before successful staging. An earlier staging invocation had been denied before execution; no alternate copying path was used. On resumption, the existing helper succeeded:

```text
node scripts/add-godot-game.mjs .hooray/pixel-fill-source/build/web pixel-fill
public/play/pixel-fill: staged (0.1 MB pack)
```

Exported/staged pack `cmp` returned exit 0. The helper is unchanged. Shared engine, generated PNGs and other games' artifacts remain unchanged. The staged HTML loads `/play/engine/godot.js`, executable `/play/engine/godot`, `mainPack=index.pck` and actual file sizes.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| index.pck (exported and staged) | 52924 | 54c68e808afcf93f2f7c1b85a0f4a8028e93a524fd350f6f92c781829b1b4591 |
| index.html (raw export) | 2512 | 22c2c67272c7a81d1cb2d94e3144698572ce5fec34161743d8bd1c9be8535f5f |
| index.html (staged) | 2574 | 2a135aaa21c4ef8facbffee475fecea331328c6ec70be396dbe302cb6fa29ec7 |
| index.js / engine godot.js | 279815 | 33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba |
| index.wasm / engine godot.wasm | 39514754 | fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0 |
| index.audio.worklet.js | 7298 | 5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3 |
| index.audio.position.worklet.js | 2973 | be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8 |

Import cache bytes can vary between exports. Whole-pack SHA identifies this exact artifact, not a promise of cross-machine byte reproducibility. Regression tests check its directory, MD5 integrity, required runtime resources, development-resource exclusion, current source/hash identity and unchanged shared engine.

## Verification and outstanding browser gate

| Gate | Observed outcome |
| --- | --- |
| Godot doctor | Passed, 4.7.2.stable |
| Godot check | Passed, 5 scripts parse |
| Godot scene smoke | Passed, HOORAY_READY without error |
| Godot Web export | Passed |
| Engine compatibility and exported/staged pack comparisons | Passed |
| Focused TypeScript/Node checks after new staging | Passed: `npx --no-install tsc --noEmit`; 8/8 Node tests including fresh Astro production build and runner syntax/argument preflight |
| Website desktop/touch browser journey | Not run here; waived for this build-and-PR delivery by the operator, who reports testing in the game repository |

The verification-phase command is also wired into `.github/workflows/pixel-fill-browser.yml` for affected pull requests and manual dispatch. CI runs the artifact regression pins first, derives the intended pack hash from those checked public bytes, then runs the browser gate and retains `.hooray/reports/pixel-fill/` as `pixel-fill-browser-evidence`, including on failure. This makes the gate executable in verification rather than relying on focused-test discovery. A configured workflow is not a passing run; its outcomes must still be observed.

The verification-phase command is:

```text
npm run test:browser -- 54c68e808afcf93f2f7c1b85a0f4a8028e93a524fd350f6f92c781829b1b4591
```

The runner requires this exact staged hash before launching, builds production output, owns a preview on port 15432, and uses pinned development-only Playwright Core 1.66.0 with installed `/usr/bin/google-chrome` (`CHROME_PATH` override). It visits `/games/`, follows the detail route, presses Play, starts a picture, performs real mouse and CDP touch container drags and checks resulting cells, exercises Restart restoration and reload/relaunch, tests direct play and verifies served pack bytes. It allows the site's existing `https://fonts.googleapis.com` and `https://fonts.gstatic.com` origins, while still failing on actual failed requests, HTTP errors, console errors and unexpected external hosts. A verification environment must permit those font origins; they are not in the execute shell's network allowlist. Do not bypass a network denial or mask failed requests.

Runner ownership follow-up: readiness now explicitly rejects `Port 15432 is in use` before considering readiness, rejects alternate ready ports, and waits for the complete `http://127.0.0.1:15432/` URL. A diagnostic containing the port number alone can no longer start the journey against an unrelated server. This code fix is not browser acceptance evidence.

Outputs: `.hooray/reports/pixel-fill/<pack-sha>/results.json` and desktop/touch screenshots. No website browser journey or screenshot review is claimed here. For this publication, the operator explicitly narrowed delivery to “Just make the build and pr” and reported that the game was tested in its source repository. That instruction waives additional website browser acceptance for this build-and-PR delivery; it is not independent evidence that those checks passed here. The runner and workflow remain available for subsequent verification. Physical-phone feel/performance remains unverified here.

Locked dependencies and generated Astro types were prepared without unrelated upgrades. npm reported 19 existing vulnerabilities (3 low, 3 moderate, 12 high, 1 critical). No standalone formatter/linter is configured.

## Publication handoff

Branch `hh/site-1sa` starts from site `323c797a` (merged PR #47). Worker does not commit, push, create PRs, merge or close tickets. The orchestrator owns verification/review and regular PR publication against master. Live publication additionally requires an authorized merge, successful Pages workflow for its merge SHA and observation of live catalog/detail/play routes plus served pack identity. Neither live deployment nor browser acceptance is claimed by this receipt.
