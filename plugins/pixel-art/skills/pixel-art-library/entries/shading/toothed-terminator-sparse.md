---
id: shading/toothed-terminator-sparse
type: rule
title: Break a light/dark boundary with a few sparse tongues
scope:
  kind: [prop, scene]
  view: any
  material: [ice, snow]
  colors: [8, 45]
  size: [24, 256]
  not_for:
    - plane edges inside faceted ice, which stay hard
topic: [shading, cluster]
method: [hand-grid, procedural]
numbers:
  - v: "tongues 1-2 px wide, 1-4 px long; about 2 down and 2 up per 10 px"
    basis: measured
  - v: "failed test: teeth on every column"
    basis: measured
evidence:
  - look: "10 px boundary: up tongue 1-2 px x 4 rows, down tongues of 2, 3, 4 rows"
  - look: "failed: rectangular teeth at every column"
sources: [ref-098, briefs/the-listener-under-the-ice]
failure_modes:
  - "A tongue per column reads as a torn edge."
---
Where a light band meets a dark one, push a few tongues across, alternating up and down, each a different length, on a mostly straight line.
