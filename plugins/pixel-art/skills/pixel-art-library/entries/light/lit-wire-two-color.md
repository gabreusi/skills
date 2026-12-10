---
id: light/lit-wire-two-color
type: rule
title: Light a thin wire or strut with one lit pixel on its light-facing side of a dark 1-px line
scope:
  kind: [scene, prop]
  view: any
  material: [metal]
  colors: [12, 25]
  size: [40, 90]
  not_for:
    - lines far from the light source
topic: [light, line]
light: [rim, emissive, night]
method: [procedural, hand-grid]
numbers:
  - v: "dark 1-px line plus a lit pixel per step on the side facing the lamp"
    basis: measured
  - v: "lit stretch only near the source; slopes 1:1 or 2:1"
    basis: measured
evidence:
  - look: "2:1 guy wire: black pixels with a red pixel above each step"
sources: [ref-013]
failure_modes:
  - "A fully colored wire reads as a neon line, not a lit one."
---
Draw the wire dark, then pair each stair step with one pixel of the light's color on the lit side, fading out with distance.
