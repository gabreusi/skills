---
id: light/constant-lift-shaft-overlay
type: rule
title: Paint light shafts or patches as a last layer lifting each color beneath one step
scope:
  kind: [scene]
  view: any
  material: any
  colors: [11, 60]
  size: [100, 840]
  not_for:
    - no dominant vertical light
topic: [light, fx]
light: [key-top]
method: [parametric-spec, procedural]
numbers:
  - v: "+0.11 L on every masked color"
    basis: measured
  - v: "near shafts solid 6-8 px; far ones on alternate columns"
    basis: measured
  - v: "arch: wall colors to lit twins, L .58 to .83"
    basis: measured
evidence:
  - look: "shaft lifts water and body alike"
  - look: "one pale mint band runs down the fall, lighter than both sides"
  - look: "arch edge by color change only"
sources: [ref-018, ref-063, ref-006]
failure_modes:
  - "Unsnapped alpha floods the palette."
---
Add shafts last: raise every covered pixel one fixed lightness step, snapped to a lifted copy of its base; solid masks near, striped far.
