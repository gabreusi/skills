---
id: light/glow-ring-around-outline
type: rule
title: Ring a magic item with 1 px of a bright accent outside its outline
scope:
  kind: [item]
  view: any
  material: any
  colors: [10, 22]
  size: [21, 46]
  not_for:
    - mundane items; the ring reads as enchantment
topic: [light, readability, outline]
light: [emissive]
method: [hand-grid, parametric-spec]
numbers:
  - v: "1-px gold ring; base vs background at least 0.1 L apart or a ring"
    basis: guard
  - v: "leave 1 px of margin to the canvas edge"
    basis: guard
evidence:
  - look: "gold ring hugging the dark outline all around"
sources: [ref-114]
failure_modes:
  - "Without a ring or a value gap the item sinks into a same-value background."
---
In the last pass, surround the outline with a 1-px ring of one saturated light accent; it separates the item from the background and signals magic.
