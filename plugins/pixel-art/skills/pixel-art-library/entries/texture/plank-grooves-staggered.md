---
id: texture/plank-grooves-staggered
type: rule
title: Split planks with a 1-px darkest groove per board edge; stagger the ends
scope:
  kind: [prop, tile]
  view: any
  material: [wood]
  colors: [8, 19]
  size: [32, 105]
  not_for:
    - sprites near 24 px, which drop grooves
topic: [texture, form]
method: [parametric-spec, hand-grid]
numbers:
  - v: "grooves 1 px wide; board ends offset 1-3 px"
    basis: measured
  - v: "boards 9-10 px; 1-px light bevel on top; grain 1x3-20 px"
    basis: measured
evidence:
  - look: "dark grooves along boards; stepped end faces"
  - look: "tan bevel rows, navy seams, staggered joints"
sources: [ref-148, ref-147]
failure_modes:
  - "Straight, evenly spaced grooves read as a printed pattern."
---
Draw one 1-px groove in the darkest shadow step along each board edge, parallel to the long axis; light each board's top row; break it in places, offset the board ends 1-3 px and tell end faces apart by tone, not extra lines.
