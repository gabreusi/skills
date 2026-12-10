---
id: fx/rain-on-glass-pixel-flips
type: rule
title: Show rain seen through a window by flipping glass pixels between two adjacent steps in short vertical runs
scope:
  kind: [scene, effect]
  view: any
  material: [glass, rain]
  motion: [loop]
  colors: [26, 57]
  size: [43, 96]
  not_for:
    - rain falling in open air in front of the scene
topic: [fx, cycle]
light: [diffuse]
method: [procedural, palette-animation]
numbers:
  - v: "2-3% of window px per frame, vertical runs 2-6 px, neighbour cyan steps only"
    basis: measured
  - v: "about 117 px change per frame; 96 frames x 100 ms, no sub-cycle repeats"
    basis: measured
evidence:
  - look: "cyan panes with 1-px vertical runs one step darker; frame untouched"
sources: [ref-049]
failure_modes:
  - "Flips outside the glass or across non-adjacent steps read as static."
---
Mask the glass; each frame recolor a few short vertical runs to the next step and back, never touching the frame.
