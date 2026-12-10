---
id: shading/two-tones-by-region
type: rule
title: On sprites under about 35 px, give each material two flat tones and place the dark one by part
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [11, 42]
  size: [6, 35]
  not_for:
    - sprites of 64 px and up, where two flats look empty
topic: [shading, palette]
method: [hand-grid, procedural]
numbers:
  - v: "pair 0.1-0.25 L apart; dark hue 20-50 deg toward blue or purple (tans toward red)"
    basis: measured
  - v: "max 2 tones per material"
    basis: guard
evidence:
  - look: "purple on far limbs, back and tail; pink body"
  - look: "dark blue on the brim and robe opening"
sources: [ref-039, ref-057]
failure_modes:
  - "Light-vector shading turns flat sprites into pillows."
---
Put the dark tone on named parts (far limbs, underside, back, brim, belt), not on the side away from a light.
