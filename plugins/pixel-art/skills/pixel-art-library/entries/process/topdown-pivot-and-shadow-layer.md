---
id: process/topdown-pivot-and-shadow-layer
type: rule
title: Pivot Y-sorted props on the base row; shadow on its own layer
scope:
  kind: [prop, character, creature]
  view: [top-down, three-quarter]
  material: any
  colors: [9, 19]
  size: [16, 84]
  not_for:
    - bridges
topic: [process, composition]
method: [modular-cutout, parametric-spec]
numbers:
  - v: "flat shadow about 38 px: 2x the base, 1.0x the 39-px prop"
    basis: measured
  - v: "L-wall in 5 segments, one pivot each"
    basis: measured
evidence:
  - look: "base ends row 56; wider flat shadow"
  - look: "wall in segments, offset line at each foot"
sources: [ref-137]
failure_modes:
  - "A centre pivot or baked shadow mis-sorts the prop."
---
Pivot at the bottom opaque row (floaters: shadow centre); split tall or bent props.
