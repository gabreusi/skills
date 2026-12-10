---
id: outline/stagger-parallel-line-steps
type: rule
title: Step an inner parallel line at different columns than the outline it follows
scope:
  kind: [prop, item, ui]
  view: any
  material: any
  colors: [4, 9]
  size: [27, 60]
  not_for:
    - walls that must keep constant weight (pipes, rims)
topic: [line, outline, aa]
method: [hand-grid, procedural]
numbers:
  - v: "highlight 2,1,1,2; groove 1,1,1 (good) vs 2,2 (bad)"
    basis: measured
  - v: "coincident step columns under 50%"
    basis: target
evidence:
  - look: "groove steps between highlight steps (right-corner-tl: aligned, chunky)"
sources: [ref-066]
failure_modes:
  - "Concentric offsets stack equal steps into banding."
---
Give each inner parallel line (bevel, groove, double outline) runs whose steps fall between the outer line's steps, with no 0-px gap.
