---
id: form/dark-hair-strand-lines
type: rule
title: Fill dark hair as one near-black mass and cut 1-px lighter strand lines along the flow
scope:
  style: [anime]
  kind: [character]
  view: any
  material: [hair]
  colors: [2, 69]
  size: [134, 349]
  not_for:
    - light or mid-value hair (use strand bands)
topic: [form, texture]
method: [hand-grid, vector-raster]
numbers:
  - v: "teal strands L 0.35 on 5% of px; olive sheen L 0.56 under 1%"
    basis: measured
  - v: "3 colors: strands are 1-px ground-color gaps"
    basis: measured
evidence:
  - look: "teal strands, olive sheen on black"
  - look: "cream gaps cut into dark hair"
sources: [ref-024, ref-012]
failure_modes:
  - "Strands under 4 px read as noise."
---
Fill the hair with the darkest color, then cut connected 1-px strand lines along the flow in a lighter tone (the ground color in tiny palettes); one small sheen run at most.
