# Hooray! Pixel Fill — shaped-container sand rebuild receipt

Ticket: site-waf. Static provenance for the staged Web export, not proof of browser acceptance or live deployment. Supersedes the site-ohx export receipt.

## Source publication and identity

User's amended scope: build and publish the new upstream version, without a parallel gameplay redesign. Authenticated GitHub API `repos/KoushikDasika/hooray_racing/commits/main` resolved to `e5201014927834bba812a021b1db53a608a0cf79` (merge of PR #31, committed 2026-12-13T00:33:22Z): https://github.com/KoushikDasika/hooray_racing/commit/e5201014927834bba812a021b1db53a608a0cf79 . Project: `games/pixel-fill/game`.

Upstream already implements horizontal 2×1, vertical 1×2 and large square 2×2 containers, footprint collision, fixed-step falling/diagonal sand movement, local matching-color outlets, capacity percentages and full-container removal. The solver plays legal moves and simulation ticks to certify generated boards; rejected boards return to the menu. Portrait drains downward; landscape transposes the system so gravity points right. The site instructions now describe this behavior. Prompt history was not fabricated.

Cross-repository Git fetch was denied by the Git tool. Source was materialized from the pinned API content reads recorded in this session and rechecked against a fresh authenticated recursive tree read for this commit. The previously saved scratch export was absent on resume; this receipt identifies the new export, not the earlier transient build. All 14 runtime/configuration files below matched their Git blob SHA-1 before import/export in `.hooray/pixel-fill-e520-source/`:

| Project-relative file | Git blob SHA-1 |
| --- | --- |
| export_presets.cfg | cf9c9f1b680fcb7e70b52f2ffa8c81a899196436 |
| main.tscn | 179f147450114201ac87a0bdf763f100a32cb6f7 |
| project.godot | 114fcdc8c2aff5f6c993a0579b50d6b64c9c17e6 |
| scripts/catalog.gd | a5e6697b1a02daa2b0d51c4b04b46c1d64fd0ef6 |
| scripts/catalog.gd.uid | 1a61471108345965a4549913086610c12e969890 |
| scripts/layout.gd | 75ea0e8cd7ee29763d571554dd57ebcad24ae331 |
| scripts/layout.gd.uid | eda17b7c95c7253fca9bc8cd2e0b6be17d3a066d |
| scripts/main.gd | 1f57969e2f3fcfbe0a100c871b2129443fa069f5 |
| scripts/main.gd.uid | a0e5293a6174f4a9cadbcb8fa3c8bc7365eac17e |
| scripts/puzzle.gd | 279263d5ed2aaf47188aac40e4d50dc6036ee251 |
| scripts/puzzle.gd.uid | a6fd61768d12c35434617642b3bb02068775143c |
| scripts/solution.gd | a58bd96076ced262ac79f9199923279311a5953a |
| scripts/solution.gd.uid | 6163de59362ce35f29ed2c4d321fa9ea56860ea4 |
| web/shell.html | a344927e7c649d21d23135841dc7ef9554b49458 |

No upstream runtime, scene, project configuration or export preset was modified. Development-only tests/e2e/addons were not materialized and are not shipped. The website is not the authoritative gameplay source.

## Exporter and invocation

`godot(action="doctor")` passed: Godot 4.7.2.stable at `/home/halcyonicstorm/.local/share/hooray/godot/godot`, with GdUnit4 6.2.3 and export templates in the same directory. The unchanged Web preset uses `variant/thread_support=false`, `variant/extensions_support=false`, `html/custom_html_shell="res://web/shell.html"`, `export_path="build/web/index.html"`, no custom-template override, and excludes `addons/gdUnit4/*, tests/*, e2e/*, build/*, reports/*`.

Invocation: `godot(action="export", path=".hooray/pixel-fill-e520-source", preset="Web")`. Actual output:

```text
godot export: ok
exported Web to build/web/index.html; it ships no test or addon code
```

## Export bytes

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| index.html (before staging) | 2500 | 1b1883076aef5c0371956ff03993ffb9736ef9b09dbf4aa219f704fd7f464e4d |
| index.js | 279815 | 33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba |
| index.wasm | 39514754 | fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0 |
| index.pck | 35948 | 534f697fc21e1436ce37dad69d31895d9c9b93e0e906e3df9fbd1a4a638641cb |
| index.audio.worklet.js | 7298 | 5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3 |
| index.audio.position.worklet.js | 2973 | be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8 |

Importer-generated `.godot` cache resources can vary across imports; the whole-pack hash pins this artifact rather than promising byte-reproducible exports. Regression tests validate the PCK directory, MD5 integrity of every indexed resource, all five runtime scripts (including the new solver), absence of the obsolete maze generator and development resources, and this whole-pack hash.

## Staging and compatibility

Before staging, all four exported engine files were compared byte-for-byte against the committed `public/play/engine/godot*`: identical. `node scripts/add-godot-game.mjs .hooray/pixel-fill-e520-source/build/web pixel-fill` returned `public/play/pixel-fill: staged (0.0 MB pack)`.

The staging script is intentionally unchanged: its existing shared-engine rewriting handles this export correctly. Shared engine, generated PNGs and other games' assets are unchanged. Staged pack bytes equal the fresh export. Staged HTML is 2562 bytes, SHA-256 `2027857ef66db1622fd9500350a9a3b70b9d9dca54ca2194b585ef434ae37729`, and loads executable `/play/engine/godot`, script `/play/engine/godot.js` and `mainPack=index.pck` with actual file sizes.

## Gate results and remaining checks

| Invocation | Result |
| --- | --- |
| Godot doctor | Passed: 4.7.2.stable |
| Godot check, `.hooray/pixel-fill-e520-source` | Passed: 5 scripts parse |
| Godot smoke, same path | Passed: HOORAY_READY, no error |
| Godot export, same path, Web preset | Passed: fresh release output above |
| Focused website verify (assets, receipt, catalog and `scripts/overdrive.test.mjs`) | Passed: `npx --no-install tsc --noEmit`; 6/6 Node regression tests including a fresh Astro production build in test setup |
| Upstream unit/integration suites, Web journeys and staged-route browser acceptance | Not run during execute; deferred to loop verification, not waived |

Node dependencies and Astro content types were prepared with `npm ci` and `npm run astro -- sync`, with no manifest/lockfile changes. No standalone formatter/linter is configured in package.json. Installation reported 19 existing dependency vulnerabilities (3 low, 3 moderate, 12 high, 1 critical); dependency upgrades are outside this rebuild.

The source commit's GitHub check-runs query returned an empty list; no upstream CI success is claimed. For remaining gameplay gates, acquire the development suites and prerequisites from the same pinned commit under `games/pixel-fill/game/tests/`, `addons/` and `e2e/`. They should verify conservation, local color/capacity rules, varied-footprint collisions, solver replay, restart, and real drag/flow in portrait and landscape. Website regression checks cover publication integrity and listing/detail/play-link behavior, not sand simulation correctness. No historical operator waiver applies.

## Website publication and deployment

Website branch: `hh/site-waf`, based on `7c57dcb69b8d78c9bd664e4fa32c6ba3b23cce99` (merged PR #43). Commit/push and a regular PR against `master` remain orchestrator-owned after verification/review. Merging to `master` triggers `.github/workflows/deploy.yml`. Neither PR delivery nor live availability is claimed at execute handoff; confirm the Pages workflow and the deployed artifact independently after publication.
