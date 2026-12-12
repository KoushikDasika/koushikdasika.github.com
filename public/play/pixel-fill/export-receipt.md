# Hooray! Pixel Fill — export and verification receipt

Ticket: site-zkh. Static provenance record for the deployed pack; not game code.

## Source identity

Authenticated GitHub API reads of `repos/KoushikDasika/hooray_racing/commits/main` resolved to `bf113848f8c13097ccfd31ce6ced33d2b47f1d6a` (merge of PR #29): https://github.com/KoushikDasika/hooray_racing/commit/bf113848f8c13097ccfd31ce6ced33d2b47f1d6a . Project: `games/pixel-fill/game`.

The local `hooray-racing` clone in the parent directory has no working tree, and the git tool cannot operate outside this workspace, so the runtime was materialized from authenticated API content reads into ignored `.hooray/pixel-fill-source/`. All 14 runtime/configuration files match the Git blob hashes from the source tree API at that commit (re-verified after the final materialization):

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

No runtime source, layout, control, scene, project-setting or export-preset changes were made. Development-only tests/e2e/addons were not materialized and are not shipped.

## Exporter, template and invocation

`godot(action="doctor")`: Godot 4.7.2.stable at `/home/halcyonicstorm/.local/share/hooray/godot/godot`, with export templates in the same directory. The installed single-thread release template is `export_templates/4.7.2.stable/web_nothreads_release.zip`. The unchanged Web preset sets `variant/thread_support=false`, `variant/extensions_support=false`, `html/custom_html_shell="res://web/shell.html"`, `export_path="build/web/index.html"`, no custom-template override, and excludes `addons/gdUnit4/*, tests/*, e2e/*, build/*, reports/*`.

Invocation: `godot(action="export", path=".hooray/pixel-fill-source", preset="Web")`. The harness imports first, then runs the pinned executable headless with `--export-release Web build/web/index.html`. Actual output:

```text
godot export: ok
exported Web to build/web/index.html; it ships no test or addon code
```

## Export bytes (final export)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| index.html | 2358 | e48ef648cc3c732aca2cfa8ae2188c8bb5b5e302b15d2fd16ac841a92a386d62 |
| index.js | 279815 | 33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba |
| index.wasm | 39514754 | fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0 |
| index.pck | 27924 | e708f36a49352f4bf81fc47188bf6a66ed44b461e737db8ff5a0164ec4632049 |
| index.audio.worklet.js | 7298 | 5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3 |
| index.audio.position.worklet.js | 2973 | be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8 |

Reproducibility note: the importer-generated `.godot` cache entries inside the PCK (compiled scene cache, class cache, uid cache) differ between import runs, so the whole-pack SHA-256 is not byte-reproducible across machines. Every compiled game resource is byte-identical across all exports of this source: `scripts/catalog.gdc` 5272b2d6bbd2adffacefe70b63f82665, `scripts/layout.gdc` 3edc6aa2984d26b0ac045a78f6f7473c, `scripts/main.gdc` f057a5c9c851982380a8731569124eca, `scripts/maze.gdc` 8545598930f7c9616149449b2d2cc333, `scripts/puzzle.gdc` 6ee9e7d9bb0546c9380fed4f72100e0e, `project.binary` 26ea6aade37914fa470bae3269b75a50, plus all `.remap` entries. The regression test pins this export's whole-pack hash.

## Staging connection

`node scripts/add-godot-game.mjs .hooray/pixel-fill-source/build/web pixel-fill` → `public/play/pixel-fill: staged (0.0 MB pack)`. The unchanged script rewrites HTML to load `/play/engine/godot.js` with `"executable":"/play/engine/godot","mainPack":"index.pck"` and updated file sizes; staged HTML SHA-256 `957cf64eff40aca15a3d677ed6a6f40f21afb8f14301bc0a9cbf65bbf9f91d79`.

All five `cmp` comparisons exited 0: exported `index.pck` equals the staged pack; exported `index.js`, `index.wasm` and both worklets equal the committed shared engine byte-for-byte. `public/play/engine/` is unchanged.

## Gate results

| Invocation | Result |
| --- | --- |
| `godot(action="doctor")` | Passed: Godot 4.7.2.stable |
| `godot(action="check", path=".hooray/pixel-fill-source")` | Passed: 5 scripts parse |
| `godot(action="smoke", path=".hooray/pixel-fill-source")` | Passed: main scene started (HOORAY_READY), no error |
| `godot(action="export", ..., preset="Web")` | Passed: output above |
| Focused `verify` (deployed assets + `scripts/overdrive.test.mjs`) | Passed: TypeScript + 5/5 Node tests, fresh Astro build |
| Godot unit/scene `test`, `web`, staged-route browser smoke | Not run in this worktree; see waiver below |

Operator waiver (this chat, 2026-12-12): "Ok assume the game has passing e2e tests. Just make the build And pr." The Godot unit/scene and web/browser acceptance gates are therefore waived for this publication by the operator; the games repo's own CI at the pinned commit is the source of truth for them. This receipt does not claim those gates passed here.

Publication: branch `add-pixel-fill`, PR against `master`; merging runs `deploy.yml`. Deployment is confirmed only after the Pages workflow succeeds and `/play/pixel-fill/` is observed live.
