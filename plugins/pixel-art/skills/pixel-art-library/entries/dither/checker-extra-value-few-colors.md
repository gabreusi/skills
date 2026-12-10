---
id: dither/checker-extra-value-few-colors
type: rule
title: Under 6 colors, make the missing mid value a narrow checker band at soft transitions only
scope:
  kind: [character, scene]
  view: any
  material: any
  style: [low-color, 1-bit, 8-bit]
  colors: [2, 6]
  size: [138, 320]
  not_for:
    - flat areas, large gradients, palettes with a spare step
topic: [dither, shading]
method: [hand-grid, frame-by-frame]
numbers:
  - v: "band 2-4 px along the fold, adjacent steps only"
    basis: measured
  - v: "2 inks: dot column, checker column, solid"
    basis: measured
evidence:
  - look: "black/red checker along a diagonal hem fold, rows 164-182"
  - look: "jamb x 56-62: dots, checker, solid"
sources: [ref-046, ref-001]
failure_modes:
  - "Checker over flat areas reads as noise."
---
Shade in flat steps; only where a fold or lit edge must look soft, lay a 2-4 px checker of the two adjacent steps along it.
