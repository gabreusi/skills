---
id: shading/highlight-step-by-rock-type
type: rule
title: Tell rock types apart by highlight contrast and shape
scope:
  kind: [prop]
  view: any
  material: [stone]
  colors: [5, 10]
  size: [40, 100]
  not_for:
    - sprites near 16 px, where one highlight is all that fits
topic: [shading, form]
method: [parametric-spec, vector-raster]
numbers:
  - v: "highlight step: igneous about .09 L, metamorphic .135, sedimentary .17"
    basis: measured
  - v: "highlights 6-12% of the rock; shadow 25-35%"
    basis: target
evidence:
  - look: "boxy grey-blue slabs, pale 1-px lines on top edges, flat faces"
sources: [ref-119]
failure_modes:
  - "One highlight recipe makes all rocks one material."
---
Igneous: dark lobes, pits, a low highlight step. Metamorphic: big clean planes with 1-px light edge lines. Sedimentary: angular facets with broad light planes.
