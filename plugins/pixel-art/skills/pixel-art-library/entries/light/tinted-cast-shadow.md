---
id: light/tinted-cast-shadow
type: rule
title: Cast a glowing item's shadow as one flat ground tone pulled toward its glow hue
scope:
  kind: [item, prop]
  view: any
  material: [gem]
  colors: [22, 49]
  size: [18, 42]
  not_for:
    - scenes with one shared shadow color (palette/shared-dark-anchor)
topic: [light, palette]
method: [parametric-spec, hand-grid]
numbers:
  - v: "ground darkened .10-.15 L, hue pulled to the backlight"
    basis: measured
  - v: "6-7 rows tall under 18-42 px objects"
    basis: measured
evidence:
  - look: "violet shadow, pink glow spilling in"
sources: [ref-089]
failure_modes:
  - "A neutral grey shadow cuts the item off its glow."
---
Ground the item with one flat shadow tone: the ground color darkened and tinted toward the item's backlight hue.
