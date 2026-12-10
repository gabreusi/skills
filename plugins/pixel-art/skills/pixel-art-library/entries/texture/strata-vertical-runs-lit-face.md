---
id: texture/strata-vertical-runs-lit-face
type: rule
title: Texture lit rock faces with vertical 1-3 px runs; keep shadow faces 2 tones
scope:
  kind: [scene, prop]
  view: any
  material: [stone]
  colors: [40, 90]
  size: [62, 138]
  not_for:
    - "rocks under 10 colors: texture/grain-along-strata"
topic: [texture, shading]
light: [dusk, key-side]
method: [paint-downscale, vector-raster]
numbers:
  - v: "runs 1-3 px wide, 3-8 px long, 3-4 adjacent steps"
    basis: measured
  - v: "38 colors in the butte"
    basis: measured
evidence:
  - look: "lit left faces: vertical red/salmon runs; right faces flat plum, no line"
sources: [ref-034]
conflicts:
  - "texture/grain-along-strata: 5-10 colors, dashes"
failure_modes:
  - "Shadow-face texture breaks the two planes."
---
Split the rock into lit and shadow planes; texture lit faces with runs of adjacent steps along the strata; shadow faces stay 2 tones.
