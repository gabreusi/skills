---
id: palette/cloud-ramp-hugs-sky
type: rule
title: Keep a 3-tone cloud ramp within about 0.2 L of the sky, no tone darker than the sky
scope:
  kind: [scene]
  view: any
  material: [cloud, sky]
  colors: [3, 6]
  size: [60, 138]
  not_for:
    - storm clouds
topic: [palette, ramp]
light: [key-top-right]
method: [parametric-spec, vector-raster]
numbers:
  - v: "body +.08 L over sky; light +.10 (C -.05); shadow -.04 L, hue +11 to violet"
    basis: measured
  - v: "darkest cloud tone at least .03 L above the sky"
    basis: guard
evidence:
  - look: "mid-blue body, pale crescents, violet-blue base band, all lighter than the sky"
sources: [ref-077]
failure_modes:
  - "A dark outline or shadow below the sky value makes a sticker."
---
Derive body, light and shadow from the sky in small steps of one hue family; no outline, edges take the local light or shadow.
