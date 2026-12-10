---
id: light/puddle-reflection-color-chunks
type: rule
title: Reflect a figure in a small puddle as a few inverted color chunks, not a mirror image
scope:
  kind: [scene]
  view: any
  material: [water]
  colors: [36, 81]
  size: [144, 324]
  not_for:
    - "large calm water or glossy floors (light/floor-reflection-near-floor-value)"
topic: [light, detail-density]
method: [hand-grid]
numbers:
  - v: "2-3 px inverted chunks of the subject's main colors on a dark strip"
    basis: measured
evidence:
  - look: "dark mud; two thin strips hold mint-white, grey and red specks from the horse and saddle"
sources: [ref-032]
failure_modes:
  - "A full flipped copy in a tiny puddle pulls focus from the figure."
---
Below the figure, lay a dark strip and drop in a few 2-3 px flipped chunks of its brightest and most saturated colors.
