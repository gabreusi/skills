---
id: palette/swap-slot-value-guard
type: anti-pattern
title: Never let a palette-swap slot land within 0.08 L of the ground or a color it touches
scope:
  kind: [character, creature, item]
  view: any
  material: [hair, cloth]
  colors: [11, 24]
  size: [170, 382]
  not_for:
    - single-palette art
topic: [palette, readability]
method: [index-buffer, palette-animation]
check: "Per variant, each swap-slot color is >= 0.08 OKLab L from the ground and every color adjacent to it."
numbers:
  - v: "2 of 14 variants fail (frames 7, 8)"
    basis: measured
evidence:
  - look: "silver hair: dark underside strands equal the blue-grey ground; the edge dissolves"
  - look: "black hair merges with lashes, eyes and black shirt folds"
sources: [ref-048]
failure_modes:
  - "The swapped part vanishes into the ground or the outline darks."
---
Put each swappable material on its own indices, remap only those, and reject any variant whose slot color sits too close in value to its neighbors.
