---
id: shading/ice-fractured-planes
type: rule
title: Shade large ice as flat straight-edged planes in 2-3 directions
scope:
  kind: [prop, scene]
  view: any
  material: [ice]
  colors: [8, 16]
  size: [60, 184]
  not_for:
    - thin slabs; sprites under 32 px take 3-5 planes
topic: [shading, form]
method: [vector-raster, parametric-spec]
numbers:
  - v: "planes 6 px min, typically 20-200 px; neighbours 1 step apart"
    basis: measured
  - v: "failed test: berg planes became strata on a 9-row slab"
    basis: measured
evidence:
  - look: "teal, steel and royal-blue polygons 20-200 px, diagonal straight edges"
  - look: "failed: thin streaks across a 9-row ice slab"
sources: [ref-098, briefs/the-listener-under-the-ice]
failure_modes:
  - "Smooth ramps read as plastic."
---
Cut the mass into irregular polygons, one ice step each, with glow planes on the lit side; scale the plane count to the mass, never below 6 px a plane.
