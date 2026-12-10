---
id: outline/internal-lines-lighter
type: rule
title: Draw internal overlap lines in the local darkest ramp step, lighter than the outer contour
scope:
  kind: [character, creature, item, prop]
  view: any
  material: any
  colors: [4, 39]
  size: [16, 80]
  not_for:
    - separate objects overlapping (use the outer outline)
topic: [outline, form]
method: [hand-grid, parametric-spec]
numbers:
  - v: "internal line L about 0.33; guard target: at least 0.1 above the outline"
    basis: guard
  - v: "limb over torso drawn in #306082, contour #000000"
    basis: measured
evidence:
  - look: "dark teal between spheres, black outside"
sources: [ref-110, ref-121, ref-105, ref-114]
conflicts:
  - "A lit-surface line takes the lightest step (potion)."
failure_modes:
  - "Internal lines as dark as the outline flatten overlaps."
---
Where parts of one figure overlap, separate them with the darkest step of the local ramp so the outer silhouette stays the strongest line.
