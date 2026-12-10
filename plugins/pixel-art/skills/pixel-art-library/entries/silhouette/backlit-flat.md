---
id: silhouette/backlit-flat
type: rule
title: Against a dusk sky or window, fill near objects with one tinted dark and rim only the hero
scope:
  kind: [scene, character]
  view: any
  material: any
  colors: [7, 37]
  size: [37, 405]
  not_for:
    - daylight or front-lit scenes
topic: [silhouette, light, depth]
light: [backlight, dusk]
method: [vector-raster, procedural]
numbers:
  - v: "base L .14-.21, shadow hue; hero rim at most 2 steps (+.04, +.12 L)"
    basis: measured
  - v: "window: outside L >= .64, objects L <= .40, 1-px highlights only"
    basis: measured
evidence:
  - look: "flat near-black palm, sky in the gaps"
  - look: "dark slate figure on a white arch"
sources: [ref-042, ref-014, ref-099, ref-051]
failure_modes:
  - "Interior shading or neutral black kills the backlight."
---
Fill near objects with one near-black, no interior shading; only the hero gets rim steps, on light-facing edges. Farther planes get lighter and warmer, toward the horizon.
