---
id: fx/danger-blink
type: rule
title: "Blink only dangerous projectiles, by swapping colors on a fixed shape"
scope:
  kind: [effect]
  view: any
  material: [emissive]
  motion: [loop]
  colors: [18, 39]
  size: [6, 50]
  not_for:
    - "harmless bullets, which stay static"
topic: [fx, readability]
method: [palette-animation]
numbers:
  - v: "dark and bright ramp halves swap every 60 ms (laser), 300 ms (pulse)"
    basis: measured
evidence:
  - look: "top: static green ball; bottom: the blue one that blinks"
sources: [ref-071]
failure_modes:
  - "Blinking every bullet removes the warning."
---
Alternate the whole fill between the dark and bright halves of its ramp; never move pixels.
