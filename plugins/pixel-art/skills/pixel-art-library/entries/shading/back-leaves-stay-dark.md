---
id: shading/back-leaves-stay-dark
type: rule
title: Keep back leaves in the two darkest greens; give the full ramp only to front leaves
scope:
  kind: [prop, scene]
  view: any
  material: [foliage]
  colors: [16, 36]
  size: [32, 253]
  not_for:
    - sprites under 32 px
topic: [shading, depth, detail-density]
light: [key-top-left]
method: [hand-grid, vector-raster]
numbers:
  - v: "back L .31/.38; front L .44-.55 plus top-step specular px"
    basis: measured
  - v: "speculars about 1 per 6 px of lit rim (7 px in box 42x22)"
    basis: measured
evidence:
  - look: "palm crown: rear leaves flat dark green; front leaves 3-4 greens, spirals, lone bright rim px"
sources: [ref-142]
failure_modes:
  - "Shading every leaf fully flattens the crown into one plane."
---
Fill the plant in the outline color, then light only front leaves; leaves behind the stem stay as 1-2 dark silhouettes, so depth costs no extra colors.
