---
id: outline/selective-by-light-quadrant
type: rule
title: Color each outline pixel by how its edge faces the light
scope:
  kind: [item, prop, creature, character]
  view: any
  material: any
  colors: [8, 49]
  size: [8, 100]
  not_for:
    - 1-4 color work
topic: [outline, light]
light: [key-top-left, key-top-right]
method: [hand-grid, parametric-spec]
numbers:
  - v: "far side L .205-.24; lit arc .38-.47, at least .1 above"
    basis: measured
evidence:
  - look: "lit rim within 45 deg of light"
sources: [ref-004, ref-110, ref-078, ref-133, ref-114, ref-131]
failure_modes:
  - A single outline color all round reads as a sticker.
conflicts:
  - "L floor .3 at 8-20 px, .2 at 20-70 px (ref-110)"
  - "Facets: apple no, stone and crystal yes."
---
Color each contour pixel from the local light: lit tone where it faces the light, mid-dark on sides and bottom, darkest only on the far shadow side; no AA toward the background.
