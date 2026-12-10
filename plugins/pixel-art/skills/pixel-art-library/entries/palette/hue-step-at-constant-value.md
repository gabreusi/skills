---
id: palette/hue-step-at-constant-value
type: rule
title: Tint a shadow face or a top highlight by rotating hue at constant lightness
scope:
  kind: [prop, creature, character, item]
  view: any
  material: any
  colors: [8, 18]
  size: [24, 144]
  not_for:
    - ramps that already lack value steps
topic: [palette, ramp]
method: [parametric-spec, hand-grid]
check: "The tinted tone differs from its source by < 0.02 L."
numbers:
  - v: "stone shadow face to h about 247, C about 0.03, L change < 0.02"
    basis: measured
  - v: "skin top step #63b31d h135 -> #a3a324 h110 at L 0.69"
    basis: measured
evidence:
  - look: "the cube's shadow face is a cool slate, not a darker grey"
  - look: "olive tops on the largest green lumps"
sources: [ref-133, ref-041]
failure_modes:
  - "A tint that shifts value breaks the tone order."
---
To cool a shadow face or warm a top highlight, swap its color for one of the same lightness and a rotated hue; leave the value plan untouched.
