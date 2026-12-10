---
id: outline/dark-line-only-where-ground-light
type: rule
title: Draw a dark contour only where fill or ground is light; none where dark meets dark
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  colors: [7, 61]
  size: [33, 79]
  not_for:
    - "sprites under 30 px"
topic: [outline, readability]
method: [parametric-spec, 3d-prerender]
check: "No contour where fill and ground are both under L .45."
numbers:
  - v: "line L .23 only next to ground L > .5"
    basis: measured
  - v: "none where fill L < .45 meets ground L .35"
    basis: measured
  - v: "lamps, tables lined before light; walls unlined"
    basis: measured
evidence:
  - look: "lined over the pale planet, not on navy"
  - look: "the deep-blue hull meets the slate ground with no outline"
sources: [ref-037, ref-021, ref-051]
failure_modes:
  - "A uniform outline hardens the shadow side."
---
Line an edge pixel only if ground or fill is light; where both are dark, end the fill on the ground.
