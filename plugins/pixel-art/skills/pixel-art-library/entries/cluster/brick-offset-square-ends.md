---
id: cluster/brick-offset-square-ends
type: rule
title: Break 2x2 same-color squares at cluster edges by shifting one row a pixel, like bricks
scope:
  kind: any
  view: any
  material: any
  colors: [22, 48]
  size: [24, 127]
  not_for:
    - "flat fills inside a region"
topic: [cluster, shading]
method: [hand-grid]
numbers:
  - v: "0 2x2 squares at region edges"
    basis: target
evidence:
  - look: "magenta-violet swatch rows staggered 1 px; pumpkin highlight with no square block"
sources: [ref-088]
failure_modes:
  - "Shifts that cut a pixel off its cluster make orphans."
---
After shading, find 2x2 single-color blocks on a region's edge and shift one of their rows by 1 px so ends step like brickwork; keep each shifted pixel touching its cluster.
