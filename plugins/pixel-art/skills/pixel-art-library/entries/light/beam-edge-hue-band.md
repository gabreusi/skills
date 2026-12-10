---
id: light/beam-edge-hue-band
type: rule
title: Edge a sun beam on shadow with a 1-3 px band of a hue between light and shadow
scope:
  kind: [scene]
  view: any
  material: any
  colors: [40, 88]
  size: [169, 379]
  not_for:
    - "soft glow halos"
topic: [light, palette]
light: [key-side, dusk]
method: [parametric-spec, vector-raster]
check: "Beam boundary at most 3 px wide, at most 2 in-between colors."
numbers:
  - v: "shadow h 290, light h 75-110: band rust h 40 or pink h 10-20, L .55-.65"
    basis: measured
evidence:
  - look: "yellow, orange band, purple, indigo on a 2:1 stair"
  - look: "pink and rust bands where the beam meets shade"
sources: [ref-003]
failure_modes:
  - "A blurred halo floods the palette."
---
Mask the beam; run 1-3 px along its edge in 1-2 mid-value colors whose hue lies between the light and shadow ramps.
