---
id: shading/offset-bands-not-concentric
type: rule
title: Offset shading bands toward the shadow side; never follow the outline inward
scope:
  kind: [item, prop, creature, character]
  view: any
  material: any
  colors: [8, 22]
  size: [8, 60]
  not_for:
    - cel styles
    - emissive objects
topic: [shading, light]
light: [key-top-left, key-top-right]
method: [hand-grid, parametric-spec, vector-raster]
numbers:
  - v: "lit band 30-40% of width; core shadow 2 columns in"
    basis: measured
  - v: "sphere bands 601/254/162/49 px, off-center"
    basis: measured
  - v: "N.L zones; shadow 25%+ of radius off-center"
    basis: measured
evidence:
  - look: "core red a lumpy patch, not a ring"
sources: [ref-004, ref-125, ref-131, ref-114]
failure_modes:
  - Pillow shading from distance-based fills.
---
Place light and shadow bands by the light direction, offset from the shape's center, with edges broken by 1 px here and there; keep the darkest band a column in from the shadow edge.
