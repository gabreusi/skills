---
id: fx/vortex-ellipse-stack
type: rule
title: Build a vortex from stacked, zigzag-offset ellipses filled with re-seeded horizontal streaks
scope:
  kind: [effect]
  view: any
  material: any
  motion: [loop]
  colors: [4, 9]
  size: [30, 60]
  not_for:
    - "24 px dust devils (3-4 ellipses)"
topic: [fx, form]
light: [key-side]
method: [procedural, frame-by-frame]
numbers:
  - v: "guide ellipses 27/21/13/9 px; body 32 to 15 px wide"
    basis: measured
  - v: "streaks 3-10 px long, 1-2 tall; 5 drawings, no holds, sway under 3 px"
    basis: measured
evidence:
  - look: "light left, slate right, dark mouth"
sources: [ref-145]
failure_modes:
  - "Per-pixel noise reads as TV static."
---
Narrow the ellipses downward and shift each sideways; shade by streak runs from a 5-tone ramp, light side lit, darkest only in the top mouth. Redraw the streaks every drawing; keep the silhouette.
