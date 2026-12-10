---
id: palette/three-role-palette
type: rule
title: "In 3 colors, give every region one role: light surface, saturated mid, dark mass"
scope:
  kind: [character]
  view: any
  material: any
  style: [low-color]
  colors: [2, 4]
  size: [150, 250]
  not_for:
    - sprites near 32 px; landscapes
topic: [palette, outline]
method: [vector-raster, paint-downscale]
numbers:
  - v: "light L 0.89; mid L 0.64, C 0.13, hue +30 deg; dark L 0.25"
    basis: measured
  - v: "dark about 65% of subject px"
    basis: measured
evidence:
  - look: "dark contour, olive inner contour and shade"
sources: [ref-012]
failure_modes:
  - "Dark masses swallow limbs; keep 1-px light gaps."
---
Light for lit surfaces, the saturated mid for colored cloth and props, dark for hair, dark clothes and cast shadow as one mass; draw inner skin contours in the mid and shade one side only. No fourth color.
