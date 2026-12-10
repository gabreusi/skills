---
id: light/floor-reflection-near-floor-value
type: rule
title: Reflect a figure on a glossy floor as a flipped copy in 3-4 tones close to the floor's value
scope:
  kind: [character, creature]
  view: [side, front]
  material: any
  colors: [8, 51]
  size: [12, 123]
  not_for:
    - skyline water (light/reflection-flip-darken-shift)
topic: [light, depth]
method: [procedural, parametric-spec]
numbers:
  - v: "6 colors; 4 greys within 0.07 L of the floor"
    basis: measured
  - v: "redrawn each frame: up to 6% of its region changes"
    basis: measured
evidence:
  - look: "flipped dark-grey masses 1 step below a mid-grey floor, faint accent tints"
  - look: "under tan feet at row 93, inverted leg stubs in one olive tone"
sources: [ref-016, ref-040]
failure_modes:
  - "Full-value colors read as a second figure under the floor."
---
Flip the figure below its ground line and map every color to a few floor-value tones tinted by its hue family; update it every frame.
