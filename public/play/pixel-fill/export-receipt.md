# Hooray! Pixel Fill — export and verification receipt

Ticket: site-zkh. This static receipt records observed export evidence; it is not game code. Publication, deployment and the outstanding acceptance gates below are not claimed complete.

## Source and preservation

Authenticated GitHub API reads of `repos/KoushikDasika/hooray_racing/commits/main` resolved to `bf113848f8c13097ccfd31ce6ced33d2b47f1d6a`, including a repeat resolution during review. Source: https://github.com/KoushikDasika/hooray_racing/commit/bf113848f8c13097ccfd31ce6ced33d2b47f1d6a . Project: `games/pixel-fill/game`.

Runtime source was materialized via authenticated API content reads in the worker's ignored `.hooray/pixel-fill-source/` directory, not a clone. Tests, e2e and the development addon were not materialized. No runtime source, layout, control, scene, project-setting or export-preset changes were made. The following Git blob hashes were obtained from the source tree API and independently matched against the materialized files:

| Project-relative file | Git blob SHA-1 |
| --- | --- |
| export_presets.cfg | cf9c9f1b680fcb7e70b52f2ffa8c81a899196436 |
| main.tscn | 179f147450114201ac87a0bdf763f100a32cb6f7 |
| project.godot | 0a7ab798dbf172c36996a5180ff039bba28b9d80 |
| scripts/catalog.gd | a5e6697b1a02daa2b0d51c4b04b46c1d64fd0ef6 |
| scripts/catalog.gd.uid | 1a61471108345965a4549913086610c12e969890 |
| scripts/layout.gd | 829c913350fa79f38d5f821a70bdf8273b94c460 |
| scripts/layout.gd.uid | eda17b7c95c7253fca9bc8cd2e0b6be17d3a066d |
| scripts/main.gd | e9de1d60755f2a8f0eddb23cc5f69110eea02b2d |
| scripts/main.gd.uid | a0e5293a6174f4a9cadbcb8fa3c8bc7365eac17e |
| scripts/maze.gd | fa7c568e342f7dfbdb691e29b291a2cfa907e9e0 |
| scripts/maze.gd.uid | 67755d3472e84a4787615936e81538e3ebd0acf2 |
| scripts/puzzle.gd | 016b9cfef0e1dee00f04bde278a9a64001601266 |
| scripts/puzzle.gd.uid | a6fd61768d12c35434617642b3bb02068775143c |
| web/shell.html | ebb2556f958b0db0aadaf027e2bb2b4a99149429 |

The upstream UID files were restored and verified during review. The final export supersedes an earlier staged pack whose generated UID/class-cache resources differed. The final artifact below is the one staged and pinned in the regression test; it is not asserted to reproduce the earlier checksum.

## Exporter, template and actual invocation

Observed `godot(action="doctor")` output:

```text
godot doctor: ok
Godot 4.7.2.stable at /home/halcyonicstorm/.local/share/hooray/godot/godot; GdUnit4 6.2.3 and export templates in /home/halcyonicstorm/.local/share/hooray/godot
```

The installed single-thread release template was located at `export_templates/4.7.2.stable/web_nothreads_release.zip` under that toolchain directory. The unchanged preset explicitly selects `variant/thread_support=false`, `variant/extensions_support=false`, `html/custom_html_shell="res://web/shell.html"` and `export_path="build/web/index.html"`, with no custom-template override. The exclusion filter is `addons/gdUnit4/*, tests/*, e2e/*, build/*, reports/*`.

Actual supported invocation:

```text
godot(action="export", path=".hooray/pixel-fill-source", preset="Web")
```

The inspected harness implementation imports first, then invokes the pinned executable with this command shape:

```text
godot --headless --path <source-directory> --export-release Web build/web/index.html
```

Actual successful tool output (the tool summary, not a raw CLI transcript):

```text
godot export: ok
exported Web to build/web/index.html; it ships no test or addon code
```

## Measured export identity

Measured directly from the final `build/web/` export:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| index.html | 2358 | e48ef648cc3c732aca2cfa8ae2188c8bb5b5e302b15d2fd16ac841a92a386d62 |
| index.js | 279815 | 33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba |
| index.wasm | 39514754 | fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0 |
| index.pck | 27924 | 2748f115d49e98eb2f8dbd9dd3926ebd2d1ca58d3ce36571eee388f25bbd7e0f |
| index.audio.worklet.js | 7298 | 5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3 |
| index.audio.position.worklet.js | 2973 | be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8 |

These identify the exported template payloads; no template archive hash was measured.

## Connection to deployed files

Executed at blog root:

```text
node scripts/add-godot-game.mjs .hooray/pixel-fill-source/build/web pixel-fill
public/play/pixel-fill: staged (0.0 MB pack)
```

The unchanged staging script rewrites HTML to load `/play/engine/godot.js` and sets `"executable":"/play/engine/godot","mainPack":"index.pck"`, updating pack/engine sizes. The rewritten HTML SHA-256 is `957cf64eff40aca15a3d677ed6a6f40f21afb8f14301bc0a9cbf65bbf9f91d79`.

Each following `cmp` returned exit 0, including a repeat check during review:

```text
cmp .hooray/pixel-fill-source/build/web/index.pck public/play/pixel-fill/index.pck
cmp .hooray/pixel-fill-source/build/web/index.js public/play/engine/godot.js
cmp .hooray/pixel-fill-source/build/web/index.wasm public/play/engine/godot.wasm
cmp .hooray/pixel-fill-source/build/web/index.audio.worklet.js public/play/engine/godot.audio.worklet.js
cmp .hooray/pixel-fill-source/build/web/index.audio.position.worklet.js public/play/engine/godot.audio.position.worklet.js
```

Thus the staged pack is byte-identical to this export, and all shared-engine payloads are byte-identical to the existing engine, which was left unchanged.

## Actual gate results and outstanding acceptance

Observed invocations and results:

| Invocation | Actual result |
| --- | --- |
| `godot(action="doctor")` | Passed: Godot 4.7.2.stable |
| `godot(action="check", path=".hooray/pixel-fill-source")` | `godot check: ok` / `5 scripts parse` |
| `godot(action="smoke", path=".hooray/pixel-fill-source")` | `godot smoke: ok` / `the main scene started (HOORAY_READY) with no error` |
| `godot(action="export", path=".hooray/pixel-fill-source", preset="Web")` | Passed; exact output above |
| Focused `verify` on deployed assets and `scripts/overdrive.test.mjs` | Passed: TypeScript checking and 5/5 Node tests, 0 failed, 0 skipped; tests build fresh Astro output |
| Godot unit/scene `test` | NOT RUN: development tests/addon are not materialized locally |
| Godot `web` and staged-route browser smoke | NOT RUN: execute phase explicitly prohibits e2e execution; required in loop verification |

The Node test parses the PCK directory, checks resource bounds and MD5 checksums, requires all five runtime scripts, rejects addons/tests/e2e/reports/build paths, validates the final pinned pack hash, shared engine hashes, rewritten HTML configuration and production-output copies. This is artifact/build evidence, not a substitute for browser behavior evidence.

The reviewer acceptance finding remains open until the permitted verification phase obtains the development test sources at the pinned revision and runs Godot test/web plus browser checks of the staged `/play/pixel-fill/` route. Record actual startup, touch interaction, portrait layout and landscape behavior results (and screenshots) before closing. Headless `HOORAY_READY` is not claimed as browser smoke. Source equality establishes unchanged implementation, not physical-device comfort or browser behavior.

No PR merge, GitHub Pages success or live deployment is asserted by this receipt. The orchestrator owns publication against master and must verify deployment separately.
