# Charging railgun warship

Editorial illustration for the Mistral 5 announcement, not a benchmark or evidence
of any model's capabilities. The existing six scene images are preserved.

## Reproduction

Source: [mistral_railgun_warship.py](../../../assets/models/mistral_railgun_warship/mistral_railgun_warship.py).
Blender 4.0.2, metres, Z up, base-centred ground origin. Planned envelope was
approximately 90 × 44 × 22 m; measured envelope is **89.65 × 44 × 22 m**.
Budget: **500,000 triangles**, explicitly supplied to both check and export.

Run the Blender tool's `run`, `check` (`max_tris: 500000`), `render`, and `export`
(`max_tris: 500000`, `collision: none`) with name `mistral_railgun_warship`.
Then run `python3 assets/models/publish_mistral_scenes.py` to copy the approved
sheet to the public blog image. Publication integrity coverage is in
`assets/models/test_publish_mistral_scenes.py`.

## Actual gate results

- [run.json](run.json): passed; 8 meshes, **33,880 triangles**, no animations.
- [check.json](check.json): passed **92 of 92 rules**; closed geometry,
  applied transforms, named materials, ground origin; 500,000-triangle budget.
- [render.json](render.json): passed, 1.9 seconds;
  [turntable.png](turntable.png), 1024 × 1024, four 512 px views at azimuths
  45/135/225/315 degrees and 30 degrees elevation. One-metre grid and red post.
  No missing materials.
- [export.json](export.json): passed; export/re-import `before` and `after` match:
  eight meshes, 33,880 triangles, eight materials, zero actions.
- [Manifest](../../../assets/models/mistral_railgun_warship/mistral_railgun_warship.asset.json):
  Blender 4.0.2; metres; glTF **+Y up**, so dimensions are **x=89.65, y=22,
  z=44 m** (height moves from Blender Z to glTF Y); collision `none`;
  animations `[]`; preview `reports/blender/mistral_railgun_warship/turntable.png`.

Materials: `titanium_frame`, `blue_grey_armor`, `ivory_ceramic`,
`copper_conductors`, `bridge_glass`, `cyan_charging_plasma`,
`blue_engine_plasma`, `amber_warning`. The plasma and warning materials use
Principled emission. Twin rails, accelerator rings, capacitor indicators and a
contained ellipsoidal charge model a static charging pose, not a firing beam.

## Site verification

Focused `verify` passed `npx --no-install tsc --noEmit` after installing the locked
dependencies with `npm ci` and generating Astro content types with `astro sync`.
The verification tool deferred `npm run build` and `npm test` to the loop's next
verification phase; neither is claimed as passed here. It did not select the
Python publication tests, so those also remain to be run with
`python3 -m unittest discover -s assets/models`.

## Publication and visual-review limitations

Published image:
`public/assets/images/blog/trying-mistral-5/railgun-warship.png`, byte-identical to
`turntable.png`. The blog references it in both frontmatter and body, following
the existing studio-sheet publication convention.

The image read tool returned an image path and metadata, but pixels could not be
reliably inspected in this run. **Human visual review is pending**; mechanical
passes do not establish that the silhouette or charging effect reads well.

An optional `render_headline.py` camera/light setup was written for a separate
1600 × 900 cinematic image. Permission to execute it was denied, so it is
**unexecuted and unverified**, and no cinematic render is claimed or published.
A subsequent request to delete that newly created script was also denied; it is
left for review rather than bypassing that refusal. The approved tool-generated
four-view sheet is the headline image, not the optional script's output.
