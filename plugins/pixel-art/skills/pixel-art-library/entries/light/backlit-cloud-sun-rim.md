---
id: light/backlit-cloud-sun-rim
type: rule
title: With the sun behind a cloud, darken its body and rim the sun-facing edges in white
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [3, 6]
  size: [31, 69]
  not_for:
    - clouds lit from the front
topic: [light, shading]
light: [backlight, rim]
method: [hand-grid, parametric-spec]
numbers:
  - v: "light rim 1-2 px; white px singly or in short runs on edges facing the sun"
    basis: measured
evidence:
  - look: "white sun disc behind mid-blue clouds; lone white px and 2-3 px runs on cloud edges facing it"
sources: [ref-077]
failure_modes:
  - "A bright body under a backlight hides the sun."
---
Invert the front-lit recipe: darker body, a thin light rim, and white only where an edge faces the source.
