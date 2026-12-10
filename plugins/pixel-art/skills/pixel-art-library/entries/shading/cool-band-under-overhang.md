---
id: shading/cool-band-under-overhang
type: rule
title: Shade a white under a lid or brim with a 1-3 px band of two cool tones
scope:
  kind: [character, item, prop]
  view: any
  material: any
  colors: [18, 40]
  size: [29, 64]
  not_for:
    - dark materials, where the band disappears
topic: [shading, light]
method: [hand-grid, parametric-spec]
numbers:
  - v: "two tones about 0.15 L apart: #68b2dd L 0.73, #4d82ab L 0.59"
    basis: measured
evidence:
  - look: "blue band at the top corners of the sclera, rows 26-30"
sources: [ref-097]
failure_modes:
  - "A grey or warm band reads as dirt, not as occlusion."
---
Where a white surface tucks under an overhang (sclera under the lid, a label under a cork), shade its top 1-3 px in two cool tones instead of a darker grey.
