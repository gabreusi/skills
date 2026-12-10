---
id: detail-density/far-eye-sliver
type: rule
title: On a turned head, show the far eye as a 3-px sliver cut by the head contour
scope:
  kind: [creature, character]
  view: [side, three-quarter]
  material: any
  colors: [10, 21]
  size: [30, 67]
  not_for:
    - front views
    - "sprites under 24 px, where a sliver reads as a speck"
topic: [detail-density, depth, readability]
method: [hand-grid, frame-by-frame]
numbers:
  - v: "far eye 3x9 px; pupil 2-3 px wide, rows 27-29"
    basis: measured
  - v: "near eye ~11 px across with a 2x2 glint"
    basis: measured
evidence:
  - look: "3x9 strip: orange iris, plum pupil rows 27-29, black contour cutting it top-left"
sources: [ref-060]
failure_modes:
  - "A whole far eye turns the head to front view."
---
Let the head contour cover most of the far eye; keep a 3-px-wide strip with its iris and pupil colors, and no glint.
