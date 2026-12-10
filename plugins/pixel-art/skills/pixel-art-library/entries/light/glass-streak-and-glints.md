---
id: light/glass-streak-and-glints
type: rule
title: Mark glass with a curved highlight streak or 1-3 px glints on the lit side
scope:
  kind: [item, prop, scene]
  view: any
  material: [glass]
  colors: [5, 39]
  size: [21, 180]
  not_for:
    - faceted gems, matte or metal
topic: [light, shading]
light: [key-top-left, key-top-right]
method: [hand-grid, parametric-spec]
numbers:
  - v: "streak about 25% of the diameter"
    basis: measured
  - v: "glints 1-3 px, 16 px in all"
    basis: measured
  - v: "white arc with 1 grey AA px per step end"
    basis: measured
evidence:
  - look: "a cream streak follows the lit curve of the flask without a break"
  - look: "white glints on the lit side"
sources: [ref-114, ref-128, ref-062]
failure_modes:
  - "A round blob specular reads as plastic."
---
Curved glass: an unbroken near-white streak along the lit curve and a 1-px light lining inside the shadow-side outline. Flat glass: dark/light split, 1-3 px glints.
