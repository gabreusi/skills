---
id: texture/bark-scale-cells
type: rule
title: Texture bark as elongated cells split by 1-px shadow gaps, lit within one step of the form
scope:
  kind: [prop]
  view: any
  material: [bark, wood]
  colors: [8, 16]
  size: [32, 64]
  not_for:
    - sprites of 16-24 px, which keep 1-2 scale marks
topic: [texture, shading]
method: [parametric-spec, procedural]
numbers:
  - v: "cells 2-3 px wide, 3-8 px tall along the trunk; 1-px gaps; offset rows"
    basis: measured
  - v: "light field quantized to 3 levels; cells vary +-1 step; top step under 3%"
    basis: target
evidence:
  - look: "brown cells in dark-violet gaps; tan tip pixels on the lit right; left third dark"
sources: [ref-147]
failure_modes:
  - "Cells lit on their own break the form's single dark side."
---
Shade the trunk as a cylinder first; then carve cells with shadow-step gaps, shade each from the field at its centre, and put one top-step pixel on lit cells only.
