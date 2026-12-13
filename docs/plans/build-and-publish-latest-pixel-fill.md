## Goal
Rebuild the latest Pixel Fill from `KoushikDasika/hooray_racing` without redesigning gameplay, preserve the website catalog and other games, and hand verified changes to the publication orchestrator.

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
