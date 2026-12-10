---
id: tiling/edge-tiles-from-locked-master
type: rule
title: Derive edge tiles from the master with connecting pixels locked; share side profiles
scope:
  kind: [tile]
  view: any
  material: any
  colors: [8, 16]
  size: [16, 32]
  not_for:
    - single props and sprites
topic: [tiling, process]
method: [tile-assembly, procedural]
check: "Inside each role's protected mask, edge tile px equal the master."
numbers:
  - v: "protected band 2-3 px at each connecting seam"
    basis: target
  - v: "45.7% of 8x8 cells have an exact duplicate"
    basis: measured
evidence:
  - look: "carved ends with 1-2 px nibbles, joins invisible"
sources: [ref-104]
failure_modes:
  - "Altering a connecting side breaks every join."
---
For each tile role, mask the side that meets the fill plus a 2-3 px band at its seams and never write there; carve the free left and right ends once and copy them to the top and bottom rows so corners match.
