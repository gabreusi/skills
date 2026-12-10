---
id: shading/skin-flat-plus-one-band
type: rule
title: Shade stylized skin as one base flat plus one shadow band; features carry the form
scope:
  style: [anime]
  kind: [character]
  view: any
  material: [skin]
  colors: [10, 69]
  size: [46, 300]
  not_for:
    - realistic or painterly faces with modeled volume
topic: [shading, palette]
method: [hand-grid, vector-raster]
numbers:
  - v: "base over 50% of skin px; band 0.10-0.12 L darker"
    basis: measured
  - v: "pastel: shadow warmer, L -0.05, chroma +50%"
    basis: measured
evidence:
  - look: "skin flat, darker strip on the far edge"
sources: [ref-024, ref-009, ref-056]
failure_modes:
  - "Smooth skin ramps read as pillow shading."
---
Keep most of the face one skin flat, add one shadow band under the hair line or on the far edge, and let features describe the form.
