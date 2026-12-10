---
id: outline/sortable-objects-only-top-down
type: rule
title: Top-down, outline only objects that sort above the ground, not ground decor
scope:
  kind: [prop, character, tile, scene]
  view: [top-down, three-quarter]
  material: any
  colors: [7, 19]
  size: [11, 84]
  not_for:
    - side-view backdrops
topic: [outline, readability]
method: [parametric-spec, hand-grid]
numbers:
  - v: "props: 1-px black contour, inner lines in the darkest material tone"
    basis: measured
  - v: "tufts, flowers, paths, patches: 0 outline px"
    basis: measured
evidence:
  - look: "39x56 totem: closed black contour, plum inner lines; tufts beside it unlined"
sources: [ref-137, ref-141]
failure_modes:
  - "Outlined decor lifts off the ground."
---
Run the outline pass on the object mask only; decor separates by hue and value.
