---
id: process/one-color-role-per-pass
type: rule
title: Render a material prop in passes that each add one color role
scope:
  kind: [prop, scene]
  view: any
  material: [stone, wood, bark, ice]
  colors: [5, 16]
  size: [32, 184]
  not_for:
    - sprites near 16 px
topic: [process, shading]
method: [parametric-spec, index-buffer]
numbers:
  - v: "rock: lit and shadow split about 70/30"
    basis: measured
  - v: "stump: 6 stages, 1-2 new colors each"
    basis: measured
evidence:
  - look: "outline, two flat tones, shadow wedges"
  - look: "flat body, plum shadows, ringed top, no texture"
sources: [ref-119, ref-147, ref-098]
failure_modes:
  - "Texture before the light split breaks the values."
---
Each time you work over a material prop, add a single color role (a shadow, a highlight, a rim) and at most 1-2 new colors; render and check before adding another.
