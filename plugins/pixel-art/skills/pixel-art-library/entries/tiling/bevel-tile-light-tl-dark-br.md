---
id: tiling/bevel-tile-light-tl-dark-br
type: rule
title: Bevel flat side-view tiles with a 1-px light top-left edge and a black bottom-right edge
scope:
  kind: [tile, prop]
  view: [side, front]
  material: [ground, stone]
  style: [8-bit]
  colors: [8, 16]
  size: [11, 24]
  not_for:
    - shaded or volumetric tiles
topic: [tiling, light, outline]
light: [key-top-left]
method: [hand-grid, tile-assembly]
numbers:
  - v: "3 colors per tile: fill L 0.5, edge L 0.88, black; 16 px tiles"
    basis: measured
  - v: "exact 8-px tile duplicates 0.655"
    basis: measured
evidence:
  - look: "brown 16-px blocks: pale peach 1-px top row and left column, black right and bottom lines"
sources: [ref-036]
failure_modes:
  - "Gradients inside the tile break the flat era look."
---
Fill each tile flat, run one light row and column on its top-left edges and one black row and column on its bottom-right edges; no other shading.
