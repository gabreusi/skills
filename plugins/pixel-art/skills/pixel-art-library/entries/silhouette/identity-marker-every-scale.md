---
id: silhouette/identity-marker-every-scale
type: rule
title: Give each character 1-3 silhouette markers (hat, horns, sprout) kept at every size
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [10, 42]
  size: [6, 102]
  not_for:
    - props and scenery with no identity to carry
topic: [silhouette, readability]
method: [hand-grid, procedural]
numbers:
  - v: "cast silhouettes differ in 20%+ of px"
    basis: guard
  - v: "each size stage adds one appendage; horns up to 7 px"
    basis: measured
evidence:
  - look: "four classes keep one cue each: cone, wide brim, hood, raised blades"
  - look: "a two-prong hair sprout is kept on a figure 15 px tall"
sources: [ref-057, ref-056, ref-039]
failure_modes:
  - "Recolored identical blobs blur at 1x."
---
Design a unique head or headgear outline first; keep these markers at every size, and add one appendage per growth stage.
