---
id: palette/subject-shade-at-ground-value-opposite-hue
type: rule
title: Over a busy ground, put the subject's shade at the ground's mid value but the opposite hue
scope:
  kind: [creature, character, prop]
  view: any
  material: any
  colors: [11, 24]
  size: [36, 79]
  not_for:
    - "sprites under 30 px; one-hue scenes"
topic: [palette, readability]
method: [parametric-spec]
numbers:
  - v: "shade #de6b43 and ground #7091d1 both L .658, 180 deg apart"
    basis: measured
  - v: "lit mass .15 L above the shade"
    basis: measured
evidence:
  - look: "3 values: duck shade and planet share the mid grey; only the lit mass is white"
sources: [ref-037]
failure_modes:
  - "Without the hue flip the shade side melts into the ground."
---
Match the shade to the ground's mid value, flip its hue, and lift the lit mass .15 L above it.
