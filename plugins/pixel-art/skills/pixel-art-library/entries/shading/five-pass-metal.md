---
id: shading/five-pass-metal
type: rule
title: Give metal a dark greyish base, an off-centre light cap on about a quarter of it and a cool far rim
scope:
  kind: [item, prop, character]
  view: any
  material: [metal]
  colors: [8, 14]
  size: [16, 64]
  not_for:
    - 16 px sprites (keep base, light, one specular px)
    - gold or warm metals (cool rim fails)
topic: [shading, light]
light: [key-top, rim]
method: [hand-grid, vector-raster]
numbers:
  - v: "base L .33, C < .03; cap +0.19 L on 20-25%; shadow -0.07 L on 22%; rim hue +40, L +0.06; specular 1-3% above L .8"
    basis: measured
evidence:
  - look: "uneven reflected bands cross the middle of the finished sphere"
sources: [ref-105]
failure_modes:
  - "Smooth gradients make metal look like plastic."
---
Keep most of the form dark and almost grey. Let the light cover about a quarter of it, off centre, with hard edges; give the far edge a cool hue, near-white to 1-3% of the pixels, and let a few uneven bands bend with the surface.
