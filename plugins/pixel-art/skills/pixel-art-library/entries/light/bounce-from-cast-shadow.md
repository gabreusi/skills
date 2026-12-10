---
id: light/bounce-from-cast-shadow
type: rule
title: Light an object's underside with its cast shadow's hues, lifted toward the object's hue
scope:
  kind: [item, prop]
  view: any
  material: any
  colors: [35, 78]
  size: [115, 258]
  not_for:
    - small sprites (shading/reflected-light-column)
topic: [light, shading]
method: [hand-grid, parametric-spec]
numbers:
  - v: "band 6-15 px tall along the ground contact, chroma 0.19-0.25"
    basis: measured
evidence:
  - look: "red underside with violet and magenta patches in the 15 rows above the violet shadow"
sources: [ref-055]
failure_modes:
  - "A bounce in an unrelated hue reads as a second light."
---
Paint a band along the ground contact on the shadow side with the shadow's violets pushed toward the object's hue.
