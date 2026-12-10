---
id: depth/accent-tint-fades-per-layer
type: rule
title: Lighten and pale the scene's accent hue one tint per depth layer
scope:
  kind: [scene]
  view: any
  material: any
  colors: [8, 18]
  size: [213, 480]
  not_for:
    - night scenes, where accents are emitters at full strength
topic: [depth, palette]
light: [diffuse]
method: [parametric-spec, index-buffer]
numbers:
  - v: "coral #f1a4a0 near, #ebbebf far, #f3d7d9 haze"
    basis: measured
  - v: "accents C .06-.09, at most 3% of px, 1 px per window light"
    basis: guard
evidence:
  - look: "coral 1-px lights and roof dots on the near slate block; paler pink dots on the far pale block"
sources: [ref-030]
failure_modes:
  - "A full-strength accent on a far layer jumps forward."
---
Give each depth layer its own copy of the accent, lighter and less saturated with distance, so accents obey the aerial perspective.
