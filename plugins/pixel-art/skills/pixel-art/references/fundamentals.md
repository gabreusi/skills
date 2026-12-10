# Fundamentals

Rules of the parametric-spec method (`scripts/pxl.py`), with the validator ids that check them.
Format: rule, why, how the skill applies it.

## Reading and silhouette

- **FUN-01 Silhouette first.** Draw the mask (`.` vs letters) before thinking about material. Why: an
  unreadable form is not saved by texture. Apply: look at the `1x` panel of the preview, then at the
  sprite in one colour (fill everything with a `flat` single-ramp material and render).
- **FUN-09 Detail fits the size.** Starting points: 8x8 = a symbol, 16x16 = an object, 32x32 = a
  character, 64x64 = a portrait. Do not shrink a large drawing to fit; redraw the regions at the new size.
- **REV-01** At 1x, subject, pose and focus must be identifiable without zoom.

## Clusters, orphans and noise

- **FUN-02 Clusters, not loose pixels.** Group each colour into patches with a role (plane, highlight,
  shadow). Why: scattered pixels become noise at 1x.
- **ALG-12 (WARN) Orphan** = an opaque pixel with no opaque pixel among its 8 neighbours. If it is a
  highlight, a star or a spark, declare it in `intentional_pixels: [[x, y]]`; 1-px particles already
  count as intentional.
- **REV-02** If the read improves with less texture or fewer colours, remove them.

## Lines, steps and jaggies

- **FUN-03 / ALG-06 (WARN).** Straight lines use regular steps: 1:1, 1:2, 2:1, 1:3... Curves vary the
  run length monotonically (1,1,2,3 or 3,2,1,1). Sequences such as 1,3,1,3 or 2,1,3 are *jaggies*.
- The validator measures the silhouette edges and warns when a window of 4 steps varies by more than
  1 without being monotonic. Fix by moving pixels with `overrides` or adjusting the `regions` grid.
- Use `geometry.line` (Bresenham, ALG-01) when generating regions in code; never draw at high
  resolution and reduce.

## Banding

- **FUN-04 / ALG-07 (WARN).** Banding appears when a 1-px strip of an intermediate tone runs parallel to
  the boundary between two other tones for 3 or more rows, forming stacked "stairs". The edge looks
  thick and blurred.
- Fix: break the alignment (shift a step with `overrides`), merge the strips into a larger cluster, or
  drop the middle tone on that stretch. Intentional stripes and ornaments: justify them in `warnings`.

## Volume without pillow shading

- **FUN-05 / ALG-03.** Volume comes from a primitive (`sphere`, `cylinder-x`, `cylinder-y`, `box`,
  `flat`) or a `heightmap`, lit by one global light vector. Never darken "from the outside in"
  following the silhouette.
- **ALG-08 (WARN)** warns when a material's lightness correlates more with the distance to the edge
  (> 0.75) than with the light direction (+0.2). On a sphere lit from the front this can be legitimate:
  justify it.
- Wrong (pillow):
  ```yaml
  materials: {body: {ramp: [1, 4, 9], volume: flat}}   # plus concentric rings painted with overrides
  ```
- Right:
  ```yaml
  materials: {body: {ramp: [1, 4, 9, 14], volume: {type: sphere, bounds: [2, 3, 12, 12]}}}
  ```

## Outline and anti-aliasing

- **FUN-07 The outline is a style decision.** `outline: dark` (one fixed index, typical of NES, Game Boy,
  Mega Drive), `selout` (one step darker of the material's own ramp, limited to the dark half; the
  modern and SNES default) or `none` (backgrounds, tiles, pieces on a known dark ground). Keep the same
  choice for every asset of a scene.
- The outline is inside the mask (1 px within it): canvas and pivot do not change (ALG-05).
- Because it is inside, the outline swallows parts 1-2 px thick that touch the edge (a hat brim, a 2x2
  hand, a belt): they come out entirely in the dark tone. Mark the material `outline: false` (it stays
  out of the outline) or move the detail to another material; a positive `bias` does not help, because
  `selout` limits the tone to the dark half of the ramp.
- **FUN-06 Manual anti-aliasing** only with tones already in the palette, on inner transitions or over
  a known ground, through `overrides`. Never a smoothing filter or partial alpha (VAL-02).

## Native grid and scale

- **FUN-08 / VAL-12 (ERROR).** The delivered file is exactly the `canvas` at 1x. Enlarge only in the
  preview, by an integer factor and nearest neighbour. A PNG that is a 2x, 3x... enlargement, or has a
  non-integer factor (*mixels*: pixels of mixed sizes), is rejected.
- Do not rotate or scale a finished sprite to make another size or angle: draw another frame or spec.
  A horizontal mirror keeps the grid but flips the light (LIT-01): render the mirrored version with the
  same light instead of flipping the PNG.

## Dithering, sparingly

- **DTH-02** Start with `dither: none` on small and moving sprites; the pattern flickers and becomes texture.
- **ALG-04 / DTH-01** `bayer2` / `bayer4` alternate only two neighbouring steps of the same ramp,
  anchored to the canvas grid. Use them on skies, large gradients and 1-bit or CGA styles. More in
  `lighting-shading.md`.

## Quick checklist before rendering

1. Silhouette readable in one colour (FUN-01).
2. Every material has a declared volume and a ramp of 3 to 5 steps (FUN-05, COL-02).
3. Outline chosen on purpose (FUN-07).
4. No detail smaller than a real pixel: every pixel has a role (FUN-02).
