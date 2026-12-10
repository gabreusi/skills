---
id: fx/value-rank-inverted-flash
type: rule
title: Flash a big cut by remapping the scene palette by value rank, keeping its hues
scope:
  kind: [effect, scene]
  view: any
  material: any
  motion: [impact, hit]
  colors: [20, 43]
  size: [134, 300]
  not_for:
    - small hits (timing/hit-stop-flat-silhouette)
topic: [fx, timing, palette]
method: [palette-animation, frame-by-frame]
numbers:
  - v: "inverted frame held 168 ms (4 x 42 ms), then sparkles on ones"
    basis: measured
  - v: "ground #3f2896 to #fc9ace; pale moon to navy"
    basis: measured
  - v: "1-px teal/magenta/yellow fringe only above L 0.85; orphans <= 12 per 1000 px"
    basis: guard
evidence:
  - look: "sky turned flat magenta, moon disc turned navy; white four-point sparkles with 1-px teal, magenta and yellow edges"
sources: [ref-052]
failure_modes:
  - "Literal RGB inversion paints green and yellow complements."
---
Swap each color for the one at the mirrored value rank within the same hue family, hold it one beat, then add hand sparkles.
