---
id: texture/brick-cut-corners-by-scale
type: rule
title: Large bricks get cut corners and a lit top row; under 5 px, two tones
scope:
  kind: [tile, scene, prop]
  view: [front, side]
  material: [stone, building]
  colors: [14, 31]
  size: [6, 64]
  not_for:
    - rough stone walls
topic: [texture, form]
light: [key-top]
method: [tile-assembly, hand-grid]
numbers:
  - v: "14x6+: 1-px mortar, cut corners, top light row dropping at ends"
    basis: measured
  - v: "brick height under 5 px: 2 tones only"
    basis: guard
evidence:
  - look: "14x6 bricks: clipped corners, top row drops at ends"
  - look: "scene wall: 3-4 px bricks, 2 tones"
sources: [ref-075]
failure_modes:
  - "Close-up detail on small bricks is noise."
---
Pick the recipe by brick height; detail only from about 6 px.
