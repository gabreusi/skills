---
id: light/two-tone-emitter-rim
type: rule
title: On a large figure lit by a screen, replace the outline with a 2-px rim - pale tint outside, emitter hue inside
scope:
  kind: [character, prop]
  view: any
  material: any
  colors: [46, 103]
  size: [200, 450]
  not_for:
    - "subjects under about 150 px tall: drop to a 1-px rim"
topic: [light, outline]
light: [emissive, rim, night]
method: [vector-raster, parametric-spec]
check: "Rim pixels only where the edge normal is within 90 deg of the light."
numbers:
  - v: "outer L .92 C .05; inner L .87 C .15; edges with normal.light > .3"
    basis: measured
evidence:
  - look: "hair edge toward the screens: pale blue-white outside, cyan inside, no dark line"
sources: [ref-059]
failure_modes:
  - "A constant-width rim all round reads as a glow filter."
---
Leave edges facing away unlined against the dark room; on edges facing the emitter paint 2 px, the outer one a pale tint of the emitter, the inner one its saturated hue.
