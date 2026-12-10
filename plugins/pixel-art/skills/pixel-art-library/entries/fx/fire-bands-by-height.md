---
id: fx/fire-bands-by-height
type: rule
title: Color a flame by height and nesting, red outside and yellow only at the base
scope:
  kind: [effect]
  view: any
  material: [fire]
  colors: [8, 11]
  size: [8, 64]
  not_for:
    - bubbling liquid, bright at the surface instead
topic: [fx, palette]
light: [emissive]
method: [frame-by-frame, procedural]
numbers:
  - v: "red L 0.50 h 25, orange L 0.67 h 50, yellow L 0.94 h 107"
    basis: measured
  - v: "yellow in the lowest 30% only, none above 50% of the height"
    basis: measured
evidence:
  - look: "yellow along the base; orange cores inside red"
sources: [ref-085]
failure_modes:
  - "Yellow in the tips or orange outside red makes a blob."
---
Red is always the outer edge, orange only inside red, yellow only at the base; waves detached above half height are red with at most an orange core. No outline.
