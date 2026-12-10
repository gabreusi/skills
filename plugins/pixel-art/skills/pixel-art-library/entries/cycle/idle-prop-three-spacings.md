---
id: cycle/idle-prop-three-spacings
type: rule
title: Idle a figure and prop on three spacings - stepped body, late prop, drifting float
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  motion: [idle, secondary]
  colors: [28, 61]
  size: [33, 73]
  not_for:
    - "action moves"
topic: [cycle, spacing]
method: [frame-by-frame]
numbers:
  - v: "head 1-2 px, 1-px jumps held 2-6 frames"
    basis: measured
  - v: "rod tip counter-phase, 8-10 frames late in 24"
    basis: measured
  - v: "float 0-1 px per frame on a 6x9 px ellipse"
    basis: measured
evidence:
  - look: "head up, rod tip low, float deepest"
  - look: "head down, rod tip high, float highest"
sources: [ref-021]
failure_modes:
  - "One-block bobbing reads as sliding."
---
Step the body in held 1-px jumps, swing the prop opposite and late, drift a float every frame; base still.
