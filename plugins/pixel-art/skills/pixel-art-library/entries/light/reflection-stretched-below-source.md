---
id: light/reflection-stretched-below-source
type: rule
title: Reflect a light source on wet ground as a column stretched 3-5x down, widening toward the viewer
scope:
  kind: [scene]
  view: [perspective, front]
  material: [water]
  colors: [2, 3]
  size: [160, 320]
  not_for:
    - matte ground
topic: [light, depth]
light: [night, emissive]
method: [3d-prerender, procedural]
numbers:
  - v: "3-5x the source height; 36 px wide at top to about 80 px over 80 rows"
    basis: measured
evidence:
  - look: "doorway reflection: cream trapezoid from x 136-176 at row 44 widening to x 120-200 by row 120, broken by dark rows"
sources: [ref-001]
failure_modes:
  - "A same-size mirror copy reads as a second object, not a reflection."
---
Below each light, draw its reflection as a vertical column 3-5 times its height that widens with perspective, then break it with dark horizontal cuts.
