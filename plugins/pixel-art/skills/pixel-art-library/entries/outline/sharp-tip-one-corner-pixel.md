---
id: outline/sharp-tip-one-corner-pixel
type: rule
title: End pointed shapes on one corner pixel where both outline diagonals meet
scope:
  kind: [item, creature, character, icon]
  view: any
  material: any
  colors: [18, 39]
  size: [16, 80]
  not_for:
    - isometric box tips (2-px flat join)
topic: [outline, silhouette]
method: [hand-grid]
numbers:
  - v: "1 corner px per tip"
    basis: measured
evidence:
  - look: "red markers on blade, beak and feather tips"
sources: [ref-110]
failure_modes:
  - "Squared tips make blades and beaks read blunt."
conflicts:
  - "ref-101 joins 2:1 cube edges on a 2-px flat; blocks want blunt tips."
---
Finish blades, feathers, beaks and horns on a single pixel reached diagonally by both outline edges; leave the corner unfilled.
