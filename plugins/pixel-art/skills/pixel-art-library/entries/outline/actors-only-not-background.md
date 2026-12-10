---
id: outline/actors-only-not-background
type: rule
title: Outline only the actors and their front overlaps; leave terrain and backdrop unlined
scope:
  kind: [character, creature, prop, scene, tile]
  view: any
  material: any
  colors: [8, 96]
  size: [14, 114]
  not_for:
    - landscapes with no actor
topic: [outline, readability]
method: [parametric-spec, hand-grid]
numbers:
  - v: "outline 178 of 604 subject px, about 30%"
    basis: measured
  - v: "actor contour L about 0.30, under 0.35"
    basis: target
evidence:
  - look: "the figure has a black outline; the hills and grass have none"
  - look: "far houses in 2 flat planes, unlined"
sources: [ref-115, ref-029, ref-104, ref-058]
failure_modes:
  - "Outlined backdrop shapes compete with the figure."
---
Outline characters, small props and their front overlaps in 1-px dark; part terrain, tiles and buildings by value steps (tile outlines print the grid).
