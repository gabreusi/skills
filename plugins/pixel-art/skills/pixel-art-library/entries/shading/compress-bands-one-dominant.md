---
id: shading/compress-bands-one-dominant
type: rule
title: Let one middle band cover about half the lit form; squeeze the extreme bands
scope:
  kind: [item, prop, creature, character]
  view: any
  material: any
  colors: [8, 16]
  size: [27, 60]
  not_for:
    - 16 px sprites, where 3 steps collapse to one tone
    - cylinders such as trunks (loosen it)
topic: [shading]
method: [parametric-spec, hand-grid]
numbers:
  - v: "midtone 601 of 1066 px (56%), highlight 5%; target dominant 45-60%, extremes 5-15%"
    basis: target
evidence:
  - look: "compressed: the mid-light band widened (frame 0 has equal bands)"
sources: [ref-125]
failure_modes:
  - "Equal band widths read as stripes; flag shares within 10 points."
---
After placing light bands, widen one middle band until it dominates the lit area and shrink the brightest and darkest bands to slivers, keeping band order.
