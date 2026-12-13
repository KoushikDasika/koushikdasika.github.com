# Hooray! Pixel Fill — latest Web rebuild receipt

Ticket: site-5nn. Provenance for this staged artifact, not proof of PR publication or live deployment. Supersedes the site-waf receipt. Scope: rebuild current upstream and deliver a regular website PR; no gameplay redesign, merge or deployment requested.

## Source identity

Authenticated GitHub API `repos/KoushikDasika/hooray_racing/commits/main` resolved to `21bcc4c84591c88370ef6eb775fb2eb753801fff` (merge of PR #32, committed 2026-12-13T08:16:26Z): https://github.com/KoushikDasika/hooray_racing/commit/21bcc4c84591c88370ef6eb775fb2eb753801fff . Project: `games/pixel-fill/game`.

The current source adds eleven detailed pictures (including Cake roll), a charcoal presentation, brighter container rims, grain tone metadata, cached sand textures and pop effects. Existing shape-aware drag controls and portrait/landscape collection rules are retained. Site metadata now reflects eleven pictures and the actual background; controls are unchanged. No prompt history was invented.

The local source worktrees were unavailable. Changed runtime files were materialized from authenticated pinned API content reads; unchanged runtime/configuration content from earlier authenticated reads was reused only after comparing its Git blob identity with the current commit's recursive tree. All 14 runtime/configuration files below matched before import/export in `.hooray/pixel-fill-source/`:

| Project-relative file | Git blob SHA-1 |
| --- | --- |
| export_presets.cfg | cf9c9f1b680fcb7e70b52f2ffa8c81a899196436 |
| main.tscn | 179f147450114201ac87a0bdf763f100a32cb6f7 |
| project.godot | 114fcdc8c2aff5f6c993a0579b50d6b64c9c17e6 |
| scripts/catalog.gd | 01c91aa0f52829307ed66f843bfe469ef410bbd6 |
| scripts/catalog.gd.uid | 1a61471108345965a4549913086610c12e969890 |
| scripts/layout.gd | eb68a82f0a15d903e3d28ba82fc2727c5979b8dc |
| scripts/layout.gd.uid | eda17b7c95c7253fca9bc8cd2e0b6be17d3a066d |
| scripts/main.gd | 9e12e62d6e23aca2db6e7a1e99000dc0bc614221 |
| scripts/main.gd.uid | a0e5293a6174f4a9cadbcb8fa3c8bc7365eac17e |
| scripts/puzzle.gd | f8d50a2993bb87bdda5275450389d1d6359fa494 |
| scripts/puzzle.gd.uid | a6fd61768d12c35434617642b3bb02068775143c |
| scripts/solution.gd | a58bd96076ced262ac79f9199923279311a5953a |
| scripts/solution.gd.uid | 6163de59362ce35f29ed2c4d321fa9ea56860ea4 |
| web/shell.html | e44e2d3ffce05b9fa48f2a9e40de7565d50924f2 |

No runtime source, layout, project setting or export preset was changed. Development-only tests/e2e/addons were not materialized and are not shipped. The authoritative gameplay source remains the upstream repository.

## Exporter and invocation

`godot(action="doctor")` passed: Godot 4.7.2.stable at `/home/halcyonicstorm/.local/share/hooray/godot/godot`, with GdUnit4 6.2.3 and export templates in the same directory. The unchanged Web preset uses `variant/thread_support=false`, `variant/extensions_support=false`, `html/custom_html_shell="res://web/shell.html"`, export path `build/web/index.html`, no custom-template override, and excludes `addons/gdUnit4/*, tests/*, e2e/*, build/*, reports/*`.

Invocation: `godot(action="export", path=".hooray/pixel-fill-source", preset="Web")`. Actual output:

```text
godot export: ok
exported Web to build/web/index.html; it ships no test or addon code
```

## Export bytes

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| index.html (before staging) | 2512 | 1f485895999203f5d5f3fbf9251bb90f0018a50428ad049cd5654fa5f13eb868 |
| index.js | 279815 | 33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba |
| index.wasm | 39514754 | fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0 |
| index.pck | 43628 | 0e24d8ee8da429fa87b3d005c04c82876309494409a10e5421294630bbfa9ecb |
| index.audio.worklet.js | 7298 | 5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3 |
| index.audio.position.worklet.js | 2973 | be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8 |

Importer-generated `.godot` cache resources can vary between imports, so the whole-pack hash identifies this artifact rather than promising byte-reproducible builds. Regression tests validate the PCK directory, MD5 integrity of every indexed resource, all five runtime scripts, exclusion of development resources and the obsolete maze generator, and this whole-pack hash.

## Staging and compatibility

Before staging, the exported JavaScript, WASM and both audio worklets were compared byte-for-byte against committed `public/play/engine/godot*`: all identical. `node scripts/add-godot-game.mjs .hooray/pixel-fill-source/build/web pixel-fill` returned `public/play/pixel-fill: staged (0.0 MB pack)`.

The staging script is intentionally unchanged because it already handles this export and shared-engine rewriting. Shared engine, generated PNGs and other games' assets are unchanged. Staged pack bytes equal the fresh export. Staged HTML is 2574 bytes, SHA-256 `894ada46ce96526dbeb6689c0e54e516b3ff7736ddf36e36a3a2c38e5eb0adeb`, and loads `/play/engine/godot.js`, executable `/play/engine/godot`, and `mainPack=index.pck` with actual file sizes.

## Gates and handoff

| Invocation | Result |
| --- | --- |
| Godot doctor | Passed: 4.7.2.stable |
| Godot check, `.hooray/pixel-fill-source` | Passed: 5 scripts parse |
| Godot smoke, same path | Passed: main scene printed HOORAY_READY, no error |
| Godot export, same path, Web preset | Passed: fresh release output above |
| Focused website verify (assets, receipt, catalog and `scripts/overdrive.test.mjs`) | Passed: `npx --no-install tsc --noEmit`; 6/6 Node regression tests including a fresh Astro production build in test setup |
| Upstream gameplay suites and browser acceptance | Deferred to loop verification, not run during execute and not waived |

Dependencies and generated Astro content types were prepared with `npm ci` and `npm run astro -- sync`, without manifest or lockfile changes. There is no standalone formatter/linter configured in package.json. Installation reported 19 existing dependency vulnerabilities (3 low, 3 moderate, 12 high, 1 critical); upgrades are outside this rebuild.

Website regression checks cover publication integrity, metadata, listing/detail/play targets and lazy loading, not sand simulation correctness or physical-phone performance. For remaining gameplay/browser checks, acquire upstream development suites and their prerequisites under `games/pixel-fill/game/tests/`, `addons/` and `e2e/` at the pinned commit. No prior operator waiver applies.

The website PR query returned no open PRs when this run began. Website branch `hh/site-5nn` starts from `4783926b` (merged PR #44). Commit/push and a regular PR against `master` are orchestrator-owned after verification/review. PR publication and live availability are separate; neither is claimed here. Merge/deployment is outside this request.
