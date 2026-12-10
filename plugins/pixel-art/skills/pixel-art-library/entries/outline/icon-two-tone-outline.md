---
id: outline/icon-two-tone-outline
type: rule
title: Outline icons in two colors - shared near-black away from the light, local darkest toward it
scope:
  kind: [icon, ui, item]
  view: any
  material: any
  colors: [10, 76]
  size: [9, 60]
  not_for:
    - thin diagonal items (follow the edge normal)
topic: [outline, light]
light: [key-top-left, key-top-right]
method: [hand-grid, parametric-spec]
check: "Shared-dark px on the lit quadrant <= 10% of the outline."
numbers:
  - v: "shared dark (L .22) on 75% of outline px, none top-left"
    basis: measured
evidence:
  - look: "22-px disc: brown-black arc right and bottom, navy top-left"
  - look: "17-px heart: black left/bottom, umber top/right"
sources: [ref-028, ref-025]
failure_modes:
  - "An all-black outline flattens the badge."
---
Close a 1-px contour: a near-black shared by the set where the edge faces away from the light, the local darkest step where it faces it; no outward AA.
