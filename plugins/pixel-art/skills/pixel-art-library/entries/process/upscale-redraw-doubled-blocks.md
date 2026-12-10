---
id: process/upscale-redraw-doubled-blocks
type: rule
title: After a 2x nearest upscale, redraw doubled 2x2 blocks as 1-px lines and add detail
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 16]
  size: [30, 67]
  not_for:
    - "deliberate 2x teaching mixels"
topic: [process, outline]
method: [hand-grid]
numbers:
  - v: "repair changes about 20% of px (308 of 1409)"
    basis: measured
evidence:
  - look: "left: 2x2 green blocks and a 2-px dark edge; right: 1-px steps and finer highlights"
sources: [ref-118]
failure_modes:
  - "Kept 2x2 blocks double the line weight and read as mixels."
---
Find 2x2 single-color blocks on contours, rebuild the stair-steps as 1-px lines, then spend the new room on 1-px detail.
