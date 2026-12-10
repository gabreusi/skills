---
id: perspective/iso-2to1-runs-flat-tips
type: rule
title: Rasterize isometric edges as exact 2-px runs and join tips with a 2-px flat
scope:
  kind: [prop, tile, item]
  view: [isometric]
  material: any
  colors: [10, 21]
  size: [19, 87]
  not_for:
    - oblique scenes (1:1 depth edges)
topic: [perspective, line]
method: [parametric-spec, hand-grid]
numbers:
  - v: "every diagonal run exactly 2 px; top and bottom tips a 2-px flat, never a 1-px spike"
    basis: measured
evidence:
  - look: "wire cube on the iso grid: even 2-px runs, flat joins"
sources: [ref-101]
failure_modes:
  - "Generic line rasterizers give uneven runs and 1-px tips."
---
Draw each receding edge as identical 2-px runs stepping one row at a time; where two edges meet at a top or bottom tip, end both on a shared 2-px flat.
