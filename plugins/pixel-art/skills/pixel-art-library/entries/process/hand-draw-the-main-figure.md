---
id: process/hand-draw-the-main-figure
type: rule
title: Draw the main figure by hand on the grid; generate only the setting
scope:
  kind: [scene, character]
  view: any
  material: any
  colors: [8, 64]
  size: [24, 384]
  not_for:
  - pure texture or pattern pieces with no subject
topic: [process, readability]
method: [hand-grid, index-buffer, procedural]
numbers:
  - v: "the figure got the fewest pixels per idea (about 24x24 for torso, arms and hat) while the mud got the most"
    basis: measured
  - v: "draw the figure larger as an ASCII sprite and revise it in zoom at each step"
    basis: target
evidence:
  - look: "polygon-built figure: torso and arms do not read"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap]
failure_modes:
- A polygon or procedural figure loses pose and anatomy.
---
Author the main figure or object as a hand-drawn pixel map (ASCII grid or index array) and revise it in zoom; use procedural or stroke methods only for the setting around it.
