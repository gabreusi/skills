---
id: shading/metal-reflection-shapes
type: rule
title: Put 1-2 hard-edged reflection shapes on each metal face, placed independent of the light
scope:
  kind: [item, prop]
  view: any
  material: [metal]
  colors: [10, 22]
  size: [32, 72]
  not_for:
    - matte materials such as wood, which take no reflections
topic: [shading, texture]
method: [parametric-spec, hand-grid]
numbers:
  - v: "1-2 shapes, one step from the face tone, no gradient"
    basis: measured
evidence:
  - look: "darker blot on the top face; peach band inside the lit face"
sources: [ref-091]
failure_modes:
  - "Reflections that follow the light read as shadows; soft ones read as plastic."
---
After the flat face tones, add one or two flat shapes a step off the face tone at fixed spots on each face, ignoring the light direction; this is what tells metal from painted stone.
