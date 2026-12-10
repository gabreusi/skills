---
id: light/metal-cool-backlight
type: rule
title: Give metal a cool back-light rim in a hue at least 30 deg from its base
scope:
  kind: [item, prop, character]
  view: any
  material: [metal]
  colors: [8, 14]
  size: [16, 64]
  not_for:
    - coins and gold (darker brown rim instead)
topic: [light, palette]
light: [rim]
method: [hand-grid, vector-raster]
numbers:
  - v: "rim on 10-25% of the object's px (21% on the helm)"
    basis: measured
  - v: "rim hue >= 30 deg from the base"
    basis: guard
evidence:
  - look: "violet-blue bands on the crest and lower faceplate over dark slate"
sources: [ref-105]
failure_modes:
  - "A rim in the base hue reads as a lighter patch, not reflected light."
---
Reserve the edges facing away from the key light for a cool rim color clearly shifted in hue from the metal's base.
