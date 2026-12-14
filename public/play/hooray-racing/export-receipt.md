# Hooray Racing web export

## Source and toolchain

- Repository: https://github.com/KoushikDasika/hooray_racing
- Source commit: `ce71eb817f1ce8ebce1b07ed009cc764bf175781` (`main` resolved via `git ls-remote`).
- Project: `games/racing/game`.
- Exporter and matching templates: Godot **4.7.2.stable**, standard build.
- Preset: unchanged upstream `Web`, release export, `variant/thread_support=false`, GL Compatibility, no GDExtensions or service worker.
- Source acquisition: authenticated GitHub Contents/Tree API reads of all 47 runtime/configuration files (project, preset, scene, scripts and script UID files). Every local file matched its upstream Git blob SHA before export. Addons, tests, e2e and reports were not materialized or shipped. No game source, layout or controls were changed.

## Reproduction

With a clean checkout of the pinned commit and Godot 4.7.2 plus matching templates, from `games/racing/game`:

```sh
godot --headless --path . --import
godot --headless --path . --export-release Web build/web/index.html
```

In the website worktree, first compare `index.js`, `index.wasm`, `index.audio.worklet.js` and `index.audio.position.worklet.js` with their `public/play/engine/godot.*` counterparts. All four were byte-identical for this export; the shared engine is unchanged. Then stage with:

```sh
node scripts/add-godot-game.mjs <export-directory> hooray-racing
```

The staging script only rewrites engine/pack URLs and byte sizes in the upstream HTML shell, and copies the pack and available icons. Runtime source was assembled in an ignored local cache, not the sibling source checkout.

## Artifact

- Pack: `index.pck`, **142,524 bytes**.
- SHA-256: `26691a17f7ce5cdc58022318e3a3fa665b762266ca14d974fb1b33c64253d0b4`.
- Engine executable URL: `/play/engine/godot`.
- Main pack: `index.pck`, relative to `/play/hooray-racing/`.
- Existing cover and icons are retained; the cover is an existing screenshot, not a new visual capture of this build.

## Verification and scope

- Godot doctor: passed, including installed matching templates.
- Godot import: passed with no error.
- Godot Web release export: passed; export tool confirmed no test or addon code shipped.
- All four exported engine files compared byte-for-byte equal to the site's existing shared engine before staging.
- Website focused `verify`: **passed**. Commands reported: `npx --no-install tsc --noEmit` and `node --test scripts/overdrive.test.mjs scripts/overdrive.test.mjs` (10 tests passed). The test suite's `before` hook runs a fresh production `astro build`, the same build used by `npm run build`; `npm test` points at this test file. No separate formatter/linter is configured in `package.json`.
- Prerequisites repaired locally: installed locked npm dependencies and ran `npm run astro -- sync` to generate `astro:content` types. Neither package manifest nor lockfile changed. npm reported 19 existing audit vulnerabilities (3 low, 3 moderate, 12 high, 1 critical); dependency/security remediation was not part of this export refresh.
- The pre-existing blog test assumed its two Qwen Racing excerpts were the last two Racing prompts. Newer prompts invalidated that assumption; the test now selects the two recorded Qwen prompts by model and still asserts their count and exact wording. No blog or prompt-history content changed.
- Integration coverage checks the pinned pack hash, PCK resource bounds and per-resource integrity, expected runtime scripts, absence of test/addon resources, shell URLs and file sizes, unchanged shared-engine hashes, and fresh Astro output.
- Presentation inspected **in code only**: the listing retains its responsive one/two-column cards and existing cover; the detail page retains a landscape frame, device-specific instructions, full-screen link and instructions-first lazy Play. Existing six-track/two-lap/racer/drift/gliding metadata matches the source README and runtime, so catalog and page files were not changed.
- **No game tests, gameplay checks, game e2e, website e2e, browser visual review or new screenshots were run.** This receipt records export and website integration verification, not gameplay acceptance.
