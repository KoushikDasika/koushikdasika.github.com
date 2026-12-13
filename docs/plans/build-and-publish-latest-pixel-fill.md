## Goal
Rebuild the latest Pixel Fill from `KoushikDasika/hooray_racing` without redesigning gameplay, preserve the website catalog and other games, and hand verified changes to the publication orchestrator.

## site-1sa continuation
Worktree `hh/site-1sa` starts at site `323c797a` (merged PR #47). Upstream `main` resolved again to `65d528d2c1dda5347472dd00e288bfdbfabab297` (PR #34). All 14 runtime/configuration Git blob hashes were verified; only main.gd differs from the prior release. Godot doctor/check/smoke/Web export and all four engine comparisons passed. An earlier staging invocation was refused before execution; no alternate replacement was attempted. On resumption, after all four fresh engine comparisons passed, the existing staging helper succeeded. Exported/staged pack bytes match, and regression assertions now pin the new source and pack. Catalog, input instructions and cover illustration require no change because this revision changes rendering/cache performance, not gameplay or picture inventory.

A concrete browser gate is now available as `npm run test:browser -- <expected-pack-sha256>`, using pinned Playwright Core and installed Chrome, with no external browser download. For this export use `54c68e808afcf93f2f7c1b85a0f4a8028e93a524fd350f6f92c781829b1b4591`; the gate rejects any other staged release. It builds production output, owns its preview process, verifies served bytes and real mouse/touch drags, restart, reload and direct play, and records JSON/screenshots. The existing Google Fonts origins are allowed; actual failed requests, HTTP errors and console errors still fail. Run it in the loop's verification phase, not execute. Do not mark browser acceptance complete without its passing results and screenshot review. The receipt records successful staging and unfinished acceptance explicitly. The approach below is the previous completed export's historical plan.

## Approach
- Use owned isolated worktree `hh/site-wou`, based on site `06649b99`, confirmed equal to fetched `origin/master`.
- Resolve upstream default branch `main`, pin `1f5337a9da4022ae68f282bad159832ff88dac16`, and materialize `games/pixel-fill/game` through authenticated API reads. Validate all 14 runtime/configuration Git blob hashes before import.
- Use installed Godot 4.7.2 to check, smoke and release-export the unchanged single-threaded Web preset. Before staging, compare all four exported engine files byte-for-byte with the website's shared engine. Stop on incompatibility rather than replace that engine.
- Stage through `scripts/add-godot-game.mjs`, compare exported/staged pack bytes, and recreate the provenance receipt. Preserve upstream shell metadata, documenting its stale eleven-picture description while updating the website catalog to the actual fourteen pictures and random-mode behavior.
- Update focused regression assertions, retain the existing cover and authentic prompt history, and hand off after focused checks. Do not commit, push, create a PR or merge from execute.

## Files
- `public/play/pixel-fill/index.html` and `index.pck`: new release and accurate pack size.
- `public/play/pixel-fill/export-receipt.md`: source identity, exporter/template details, artifact hashes, actual gates and limitations.
- `src/lib/games.ts`: fourteen pictures and random selection semantics only.
- `scripts/overdrive.test.mjs`: pin the new source/artifact and verify current metadata while preserving existing game checks.
- No changes needed to generated images, cover, shared engine, staging helper, detail route, prompt history, manifests or lockfile.

## Verification
Completed Godot doctor, check (5 scripts parse), scene smoke (`HOORAY_READY`) and Web export. Engine comparisons and exported/staged pack comparison all passed. Focused `verify` must pass TypeScript and all 7 Node regression tests, whose setup generates a fresh Astro production build. Inspect full diff and run `git diff --check` before handoff. Full details and hashes are in the public receipt.

Browser/e2e checks belong to loop verification, not execute: open `/games/`, launch from `/games/pixel-fill/` at desktop and touch viewports, interact via actual input, restart/reload, inspect console/network errors and confirm `/play/pixel-fill/` works. No prior waiver applies. The orchestrator must publish a regular PR against `master`; live release additionally requires an authorized merge, successful Pages workflow for that merge SHA, and observed live routes and pack hash.

## Risks
- Upstream can advance: export only the pinned snapshot and state the resolution evidence.
- Staging deletes/recreates the destination: run only after engine compatibility checks, then recreate the receipt.
- Whole-pack bytes include import caches: artifact hash is an identity, not a cross-machine reproducibility guarantee.
- Upstream shell says eleven while runtime has fourteen pictures: document the discrepancy rather than alter authoritative source.
- Focused artifact tests do not establish browser gameplay or physical-phone performance; publication is not proven by a local build or open PR.
