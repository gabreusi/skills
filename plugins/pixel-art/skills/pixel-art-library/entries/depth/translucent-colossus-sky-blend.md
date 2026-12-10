---
id: depth/translucent-colossus-sky-blend
type: rule
title: Make a huge background figure translucent by blending its ramp toward the sky ramp
scope:
  kind: [creature, character, prop]
  view: any
  material: [stone, sky]
  colors: [30, 66]
  size: [131, 294]
  not_for:
    - sprite-size subjects and close-up portraits
topic: [depth, palette, light]
light: [diffuse, key-top-right]
method: [paint-downscale, vector-raster]
numbers:
  - v: "blend material ramp 40-60% toward the sky, snap to a shared palette"
    basis: target
  - v: "figure L 0.6-0.85; foreground darks below 0.5 (pines L 0.391)"
    basis: measured
  - v: "keep 3+ stone tones on the head and one darker crease"
    basis: guard
evidence:
  - look: "stone head in grey, lilac and sky blues, sky showing through gaps; saturated blue crease and 1-px cyan eyes"
sources: [ref-023]
failure_modes:
  - "Too much blend turns the figure into fog; no blend makes it an opaque statue."
---
Mix the figure's colors toward the sky's, keep it in mid-light values behind darker near land, and spend contrast only on the head.
