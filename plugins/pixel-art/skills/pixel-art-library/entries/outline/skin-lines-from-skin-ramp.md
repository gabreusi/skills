---
id: outline/skin-lines-from-skin-ramp
type: rule
title: Draw lines on skin in the skin ramp's darkest step; keep near-black for the lash line
scope:
  kind: [character]
  view: any
  material: [skin]
  colors: [18, 40]
  size: [29, 64]
  not_for:
    - sprites under about 24 px
topic: [outline, palette]
method: [hand-grid, parametric-spec]
check: "No line px below L 0.3 next to skin-ramp colors, except the lash line."
numbers:
  - v: "skin lines plum #7b324a (L 0.43) or #bf6f4a; navy only at the lash"
    basis: measured
evidence:
  - look: "brow tail, crease and lid lines in plum and brown, lash in navy"
sources: [ref-097]
failure_modes:
  - "Black lines on skin read as cuts or dirt."
---
Recolor every line that borders skin (crease, lid, brow tail) to the skin ramp's darkest or a mid step; only the lash line keeps the darkest navy.
