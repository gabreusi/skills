---
id: light/cloud-rim-line-low-sun
type: rule
title: Under a low sun, give a 2-tone cloud or peak a 1-2 px warm rim line on its sun-facing edges
scope:
  kind: [scene]
  view: any
  material: [cloud, stone]
  colors: [27, 60]
  size: [67, 150]
  not_for:
    - "sun behind the cloud (light/backlit-cloud-sun-rim)"
topic: [light, form]
light: [dusk, rim]
method: [procedural, paint-downscale]
numbers:
  - v: "rim tint L about .82, hue about 350; body 2 flat tones, no gradient"
    basis: measured
  - v: "rims laid last, as lines over the finished bodies"
    basis: measured
evidence:
  - look: "lavender and blue-grey cloud masses edged with broken pink lines"
sources: [ref-061]
failure_modes:
  - "A rim on every edge flattens the light direction."
---
Paint the body in two flats, then trace only the edges facing the sun with the scene's lightest warm tint.
