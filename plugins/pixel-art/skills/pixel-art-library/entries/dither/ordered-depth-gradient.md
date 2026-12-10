---
id: dither/ordered-depth-gradient
type: rule
title: Grade a deep background with an ordered Bayer dither over a three-color ramp
scope:
  kind: [scene]
  view: any
  material: [water, sky]
  colors: [11, 24]
  size: [64, 225]
  not_for:
    - the subject, which stays in flat bands
topic: [dither, depth]
light: [key-top]
method: [parametric-spec, procedural]
numbers:
  - v: "light dots 25% at top, none by 40% of height; dark dots 1/16 rising to a 50% checker at the bottom"
    basis: measured
evidence:
  - look: "light dots thin out row by row; dark dots start near row 61"
sources: [ref-018]
failure_modes:
  - "Error-diffusion dither crawls as noise."
conflicts:
  - "dither/off-by-default-mid-canvas says off at 20+ colors; this is a 16-color piece, 3 water colors."
---
Map each row's depth to a lightness on a 3-color ramp and threshold it with a 4x4 Bayer matrix, so dot density changes steadily row by row.
