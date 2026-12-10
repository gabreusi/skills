---
id: texture/metal-finish-gloss-or-wear
type: rule
title: Set a metal's finish by its top steps - near-whites for gloss, none plus rust for wear
scope:
  kind: [item, prop, character]
  view: any
  material: [metal]
  colors: [8, 14]
  size: [16, 64]
  not_for:
    - matte cloth or stone
topic: [texture, ramp]
method: [hand-grid, parametric-spec]
numbers:
  - v: "gloss: 2 steps above the light, up to L .95, pale rim"
    basis: measured
  - v: "worn: px above L .55 under 1%; rust flecks 2-4%, hue 27-42"
    basis: measured
evidence:
  - look: "dark mail with brown-red flecks and almost no bright px"
sources: [ref-105]
failure_modes:
  - "Near-white over 3% of the prop looks wet or chrome."
---
Treat finish as a ramp setting: polished metal gains extra steps near white and a pale rim; worn metal loses almost every step above mid-value and takes sparse single-pixel rust.
