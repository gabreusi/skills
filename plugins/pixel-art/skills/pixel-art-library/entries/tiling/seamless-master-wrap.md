---
id: tiling/seamless-master-wrap
type: rule
title: Make the fill tile seamless by drawing on a torus or by a 50% offset check and seam repaint
scope:
  kind: [tile]
  view: any
  material: any
  colors: [8, 16]
  size: [16, 32]
  not_for:
    - single props and sprites
topic: [tiling, texture]
method: [procedural, tile-assembly]
check: "Tile 3x3; neighbour-pair statistics at the seams match the interior."
numbers:
  - v: "24x24 master; seams at x 24 and 48 invisible after the fix"
    basis: measured
evidence:
  - look: "tile shifted by half with the red EDGE cross to repaint"
sources: [ref-104]
failure_modes:
  - "Shapes clipped at the tile border print the grid across the fill."
---
Draw the master with wrapping coordinates, or paint it, shift it by half its size, repaint the cross-shaped seam in the middle and shift it back.
