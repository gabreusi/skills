---
id: texture/terrain-strokes-follow-slope
type: rule
title: Texture land with short bands laid along the slope, thinner and shorter toward the horizon
scope:
  kind: [scene]
  view: [perspective]
  material: [ground, grass, sand]
  colors: [27, 78]
  size: [134, 300]
  not_for:
    - "small sprites and tiles (no painterly noise)"
topic: [texture, depth]
method: [procedural, paint-downscale]
numbers:
  - v: "bracken bands 1-3 px thick, 8-30 px long, along the slope"
    basis: measured
  - v: "flat ground stripes 1-3 px tall, 4-20 px long; scrub chroma under .06"
    basis: measured
evidence:
  - look: "colour bands and strokes run along the slope of the hill"
  - look: "flat ground stripes with the scrub gathered in clumps"
sources: [ref-035, ref-026]
failure_modes:
  - "Uniform random flecks read as static, not terrain."
---
Orient texture clusters along the land's direction (slope or horizon), and thin them toward the distance and away from the focus.
