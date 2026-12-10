---
id: palette/shared-dark-anchor
type: rule
title: Cast every shadow in one shared near-black violet; let the backdrop be an object's darkest step
scope:
  kind: any
  view: any
  material: any
  colors: [8, 16]
  size: [27, 60]
  not_for:
    - objects that must pop off the background
topic: [palette, shading]
method: [parametric-spec, hand-grid]
numbers:
  - v: "#181425 serves every cast shadow, the visor and the hood interior"
    basis: measured
  - v: "cast shadow ends in a one-step lighter fringe"
    basis: measured
evidence:
  - look: "near-black cast shadow, lighter navy fringe at its end"
sources: [ref-125]
failure_modes:
  - "Grey or per-object shadow colors break the shared light."
---
Use one near-black violet for all cast shadows, fringed by one lighter step at the far end; to seat an object in its setting, reuse the background color as its darkest ramp step.
