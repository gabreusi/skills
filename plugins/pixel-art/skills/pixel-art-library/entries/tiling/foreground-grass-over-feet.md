---
id: tiling/foreground-grass-over-feet
type: rule
title: Let 1-3 px grass tips from the platform cap overlap a standing sprite's feet
scope:
  kind: [tile, character, creature]
  view: [side]
  material: [grass]
  colors: [7, 15]
  size: [16, 42]
  not_for:
    - "stone or metal floors with no growth"
topic: [tiling, depth]
method: [tile-assembly, hand-grid]
numbers:
  - v: "tips 1-3 px tall, drawn over the feet's bottom row"
    basis: measured
evidence:
  - look: "rows 24-27: black-edged green grass tips rise 1-2 px across the bottom of a 28-px creature's black foot line"
sources: [ref-141]
failure_modes:
  - "Feet on a flat line look pasted on top of the tile."
---
Export a separate foreground-grass layer per platform tile and draw it after the actors, so a few tips cross the feet; the grass stays still while the actor moves.
