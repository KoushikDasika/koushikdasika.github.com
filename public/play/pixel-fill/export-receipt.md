# Hooray! Pixel Fill — rebuild and verification receipt

Ticket: site-ohx. Static provenance for the staged pack, not game code or proof of live deployment. Supersedes the site-zkh export receipt.

## Source identity

Authenticated GitHub API `repos/KoushikDasika/hooray_racing/commits/main` resolved to `a9f2e1c31207c747edb6567fbffaaa3b5d340b3f` (merge of PR #30, committed 2026-12-12T21:43:40Z): https://github.com/KoushikDasika/hooray_racing/commit/a9f2e1c31207c747edb6567fbffaaa3b5d340b3f . Project: `games/pixel-fill/game`; project tree `fec65725a8a8bb393168383fb4668af05e58559f`.

The unauthenticated codeload archive returned HTTP 404. Cross-repository fetch was denied by the Git tool. Runtime/configuration files were instead materialized from authenticated API content reads pinned to the commit above into `.hooray/pixel-fill-source/` in this isolated worktree. All 12 files were checked against the Git blob SHA-1s in the source tree before import/export:

| Project-relative file | Git blob SHA-1 |
| --- | --- |
| export_presets.cfg | cf9c9f1b680fcb7e70b52f2ffa8c81a899196436 |
| main.tscn | 179f147450114201ac87a0bdf763f100a32cb6f7 |
| project.godot | c5022ca352187addf0319671fdd7cdf23e4d657f |
| scripts/catalog.gd | a5e6697b1a02daa2b0d51c4b04b46c1d64fd0ef6 |
| scripts/catalog.gd.uid | 1a61471108345965a4549913086610c12e969890 |
| scripts/layout.gd | 829c913350fa79f38d5f821a70bdf8273b94c460 |
| scripts/layout.gd.uid | eda17b7c95c7253fca9bc8cd2e0b6be17d3a066d |
| scripts/main.gd | fd4bc3fbba019d4b9e9d3b373624d909cab6143d |
| scripts/main.gd.uid | a0e5293a6174f4a9cadbcb8fa3c8bc7365eac17e |
| scripts/puzzle.gd | 2e08bb7f0ddfacb011d41d451547cf974b17ac20 |
| scripts/puzzle.gd.uid | a6fd61768d12c35434617642b3bb02068775143c |
| web/shell.html | b40dd068c4fe9b2be10c834776c1f471a58750ba |

No runtime source, scene, layout, project-setting or export-preset changes were made. Development-only tests/e2e/addons were not materialized and are not shipped. The upstream gameplay now slides tiles into gaps and automatically absorbs picture pixels at the mint top edge; full tiles pop at 100%. The obsolete maze generator is absent. Site controls/goal were updated to reflect this source, with no invented prompt history.

## Exporter, template and invocation

`godot(action="doctor")` passed: Godot 4.7.2.stable at `/home/halcyonicstorm/.local/share/hooray/godot/godot`, with GdUnit4 6.2.3 and export templates in the same directory. The unchanged Web preset uses `variant/thread_support=false`, `variant/extensions_support=false`, `html/custom_html_shell="res://web/shell.html"`, `export_path="build/web/index.html"`, no custom-template override, and excludes `addons/gdUnit4/*, tests/*, e2e/*, build/*, reports/*`.

Invocation: `godot(action="export", path=".hooray/pixel-fill-source", preset="Web")`. The harness imports first and exports the release preset. Actual output:

```text
godot export: ok
exported Web to build/web/index.html; it ships no test or addon code
```

## Export bytes

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| index.html (before staging) | 2411 | 7737b98da8f861cf0c9092ffaeb1d37e22cf2d9b8a8ee7a7b33e86780b70f770 |
| index.js | 279815 | 33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba |
| index.wasm | 39514754 | fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0 |
| index.pck | 25756 | 1d000dd9809c81de713ee4337d5bac62ef8f3d2ed8ce558d2207fe314f1a75c3 |
| index.audio.worklet.js | 7298 | 5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3 |
| index.audio.position.worklet.js | 2973 | be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8 |

Reproducibility: importer-generated `.godot` cache entries can differ between imports, so the whole-pack hash identifies this artifact, not a guarantee of byte-reproducible builds. Compiled runtime resource MD5s in this pack: `scripts/catalog.gdc` 5272b2d6bbd2adffacefe70b63f82665, `scripts/layout.gdc` 3edc6aa2984d26b0ac045a78f6f7473c, `scripts/main.gdc` 34e70349b4591951c765bff7829b3d95, `scripts/puzzle.gdc` 2277a1bccedbdd128ab8f633b9e0f680, `project.binary` f1482b1199406b8eec813e2d4f9c348d. Regression tests validate the PCK directory, every indexed resource's MD5, runtime scripts, excluded development resources, and the whole-pack hash.

## Staging connection

`node scripts/add-godot-game.mjs .hooray/pixel-fill-source/build/web pixel-fill` returned `public/play/pixel-fill: staged (0.0 MB pack)`. Before staging, all four exported engine files were compared byte-for-byte with `public/play/engine/godot*`: identical. The staging script and shared engine are unchanged; no other game's assets were rebuilt.

Staged HTML is 2473 bytes, SHA-256 `226db46e6565f281a1d29aa6d6e7f18b7805d00856950e29f4ab25f24dd063ab`. It loads `/play/engine/godot.js`, executable `/play/engine/godot`, main pack `index.pck`, with actual file sizes. The staged pack is byte-identical to the export. Generated PNGs are unchanged from the previous publication.

## Gate results and remaining publication checks

| Invocation | Result |
| --- | --- |
| `godot(action="doctor")` | Passed: Godot 4.7.2.stable |
| `godot(action="check", path=".hooray/pixel-fill-source")` | Passed: 4 scripts parse |
| `godot(action="smoke", path=".hooray/pixel-fill-source")` | Passed: main scene started (HOORAY_READY), no error |
| `godot(action="export", path=".hooray/pixel-fill-source", preset="Web")` | Passed: fresh Web release output above |
| Focused site `verify` (assets, receipt, catalog and `scripts/overdrive.test.mjs`) | Passed: `npx --no-install tsc --noEmit`; 6/6 Node regression tests, including a fresh Astro production build in the test setup |
| Godot unit/scene suite, Web journeys, staged-route browser smoke | Deferred to the work loop verification phase; not run during execute, not waived |

The clean worktree initially lacked Node dependencies and Astro's generated content types. `npm ci` and `npm run astro -- sync` restored these prerequisites without manifest or lockfile changes; the focused verification then passed. No standalone formatter/linter is configured in package.json. `npm ci` reported 19 existing dependency vulnerabilities (3 low, 3 moderate, 12 high, 1 critical); dependency upgrades are outside this artifact rebuild.

The previous publication's operator waiver does not apply to this rebuild. Upstream development suites remain available at the pinned commit (`tests/unit/puzzle_test.gd`, `tests/integration/main_scene_test.gd`, `tests/fixtures/layout.json`, and `e2e/`); they must be materialized with their development prerequisites for those verification gates. The export directory is local evidence only.

Publication is owned by the orchestrator: commit/push and a regular PR against `master` remain pending at execute handoff. Merging to `master` triggers `.github/workflows/deploy.yml`. Deployment and live `/play/pixel-fill/` availability are unconfirmed for this rebuild until the Pages workflow succeeds and the staged artifact is observed live. No merge, deployment or browser acceptance is claimed by this receipt.
