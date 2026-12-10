---
id: palette/matte-cloth-three-tones
type: rule
title: Shade matte cloth in base, shadow and deep only; nothing lighter than base
scope:
  kind: [prop, character]
  view: any
  material: [cloth]
  colors: [4, 7]
  size: [30, 200]
  not_for:
    - glossy cloth such as satin
topic: [palette, shading]
method: [hand-grid, parametric-spec]
numbers:
  - v: "L about .57/.43/.33, steps .10-.14; shadows 10-50 deg cooler"
    basis: measured
  - v: "interiors below L .25 stay one flat color"
    basis: measured
evidence:
  - look: "green base, darker fold wedges, deepest green only at the rod; pale emblem"
sources: [ref-084]
failure_modes:
  - "Highlights above the base make matte cloth look shiny."
---
Use three cloth tones from one cool-shifting ramp, fold shapes in the shadow tone, the deep tone only in recesses, and leave dark areas flat.
