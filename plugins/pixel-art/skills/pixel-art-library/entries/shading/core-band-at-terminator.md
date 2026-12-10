---
id: shading/core-band-at-terminator
type: rule
title: Run a 2-4 px core shadow band in the deepest body tone along the terminator
scope:
  kind: [item, prop, creature]
  view: any
  material: any
  colors: [9, 25]
  size: [21, 48]
  not_for:
    - flat faces, blades, blobs near 16 px
topic: [shading, light]
light: [key-top-left, key-top-right]
method: [parametric-spec, hand-grid]
numbers:
  - v: "core band 2-4 px wide, N.L -0.05 to 0.2"
    basis: measured
  - v: "form shadow about 28% of the object"
    basis: measured
evidence:
  - look: "purple band on the terminator, cols 19-23"
  - look: "a violet crescent lies inside the shadow edge, before the paler rim"
sources: [ref-068, ref-131]
failure_modes:
  - "Touching the lit outline, it makes a ring."
---
Inside the shadow crescent, lay a band of the deepest body tone along the terminator; it touches the light edge, never the lit-side outline.
