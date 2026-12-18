# Mistral sci-fi follow-up

Six newly generated images replace the two sculpture images and add four scenes.
The original public files remain available for old direct links. Base commit:
`1d639bab` (merged PR #77).

## Scope clarification: direct user messages

The implementation conversation contains these consecutive user clarifications:

1. User: "No replace the existing images too"
2. Assistant confirmed replacing the two existing sculpture images and their
   sections with sci-fi landscapes, rather than appending a second gallery.
3. User: "Yes so 6 net new image renders"
4. Assistant confirmed six newly generated images total: two replacing the
   existing images, plus four additional renders.

These direct user messages amend the original ticket's 2–4-additional-image
acceptance criteria: the final post has six new scene images, replacing the two
original image references and adding four sections. The six sources, published
images and reports are intentional, not an accidental expansion. The original
sculpture image files remain intact for existing direct links. This clarification
must accompany the review and PR so reviewers do not have to infer it from the
original, unamended ticket text.

All assets use metres, Z up, closed meshes and a ground-centred origin. Blender
4.0.2 doctor passed, including CPU Cycles support. Each asset passed `run`,
`check`, `render` and `export`, with matching GLB re-imports:

| Asset (`mistral_` prefix) | Blender dimensions (m) | Meshes | Triangles | Budget | Check rules passed |
| --- | --- | ---: | ---: | ---: | ---: |
| desert_relay | 80 × 80 × 31.72 | 46 | 8,096 | 20,000 | 510/510 |
| reactor_terraces | 80 × 80 × 20.049 | 74 | 10,020 | 20,000 | 818/818 |
| orbital_gate | 48 × 40 × 32 | 18 | 2,240 | 5,000 | 202/202 |
| ice_array | 56 × 48 × 17.5264 | 21 | 920 | 5,000 | 235/235 |
| canyon_habitat | 60 × 43 × 23.1 | 41 | 556 | 5,000 | 455/455 |
| ocean_launch | 64 × 56 × 29 | 21 | 2,178 | 5,000 | 235/235 |

Reports and sheets: `reports/blender/mistral_<asset>/`, containing `run.json`,
`check.json`, `render.json`, `export.json` and `turntable.png` for each row above.
Each sheet is 1024 × 1024, four studio views at 45/135/225/315 degrees with a
one-metre grid and red one-metre reference post.

Exports: `assets/models/mistral_<asset>/`, containing the standalone `build()`
Python source, GLB and `.asset.json`. Manifests record source SHA-256, Blender
4.0.2, metres, glTF +Y up, named materials, collision `none`, no animations and
triangle counts above. Manifest dimensions use Y as height, unlike Blender Z.

## Reproduce publication

Run the Blender tool's `run`, `check`, `render`, `export` for each asset. For the
first two, pass `max_tris: 20000` to check/export; the other four use the default
5,000. Export collision is `none`; do not allow open meshes or custom origins.
Then copy the sheets to the public image folder:

```sh
python3 assets/models/publish_mistral_scenes.py
```

Publication regression tests (standard library only):

```sh
python3 -m unittest discover -s assets/models
```

They check six MDX image references, the updated lead image, published PNG bytes
and dimensions, source hashes, triangle budgets and export round-trip reports.

## Verification and visual limits

Focused `verify` passed TypeScript (`npx --no-install tsc --noEmit`). It deferred
`npm run build` and `npm test` to the orchestrator's verification phase and did
not discover the Python tests above; those must also be run during handoff.

All six render sheets were requested through image reads. This session's image
responses expose paths and metadata but not a reliably inspectable visual view;
aesthetic inspection and browser presentation review remain pending. Mesh gates
are not a visual verdict. Captions describe the procedural geometry, not a claim
of photorealism or measured model performance.

A custom Blender invocation was denied before execution by the command guard.
The supported Blender tool produced all six published render sheets instead;
there are no custom camera renders or additional download files.

Leave unrelated `.blender-hooray` runtime changes and `docs/` out of publication.
The review requested restoring the two runtime artifacts, but the Git tool denied
worktree restoration (only `restore --staged` is permitted). The index versions of both artifacts were set to base commit `1d639bab` using
`restore --staged`. `git diff --cached 1d639bab --stat -- .blender-hooray/ docs/`
confirms no publication difference from that base for these paths. Their local
worktree changes remain; do not use blanket staging that would add them back.
`docs/` intentionally needs no change.
The orchestrator owns site build/test gates, commit, push and regular PR to
`master`; this execute step does not claim those have happened.
