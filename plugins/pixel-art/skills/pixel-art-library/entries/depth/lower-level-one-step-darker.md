---
id: depth/lower-level-one-step-darker
type: rule
title: Show a lower ground level as the whole region one ramp step darker
scope:
  kind: [tile, scene]
  view: [top-down]
  material: [grass, ground]
  colors: [7, 15]
  size: [53, 118]
  not_for:
    - side-view cliffs that show a wall face
topic: [depth, shading]
method: [parametric-spec, procedural]
numbers:
  - v: "box(38,46,41,32): #3b5e20 to #234d19; rim notches a step lower"
    basis: measured
evidence:
  - look: "rows 46+: region one step darker, ragged darkest rim; tufts on both levels"
sources: [ref-141]
failure_modes:
  - "A contour around the patch reads as a hole or a decal."
---
Recolor the lower area one step down the same ramp, notch its rim with the next darker step, and keep the same tuft recipe on both levels.
