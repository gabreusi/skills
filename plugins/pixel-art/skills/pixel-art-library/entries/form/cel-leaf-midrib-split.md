---
id: form/cel-leaf-midrib-split
type: rule
title: Draw a large leaf as one face color and one shade region split at the midrib, with 1-px veins
scope:
  kind: [scene, prop, item]
  view: any
  material: [foliage]
  colors: [35, 84]
  size: [33, 75]
  not_for:
    - leaves under about 8 px
topic: [form, shading]
method: [vector-raster, hand-grid]
numbers:
  - v: "3-6 colors per leaf; veins 1 px at 1:1 or 2:1, one step off the face"
    basis: measured
evidence:
  - look: "40-px leaves in 2 flat greens, shaded half one step darker, 1-px veins, unlined"
  - look: "40-px sepal in 4-5 flat planes, one pale 1-2 px vein"
sources: [ref-008, ref-055]
failure_modes:
  - "Concentric shading turns leaves into pillows."
---
Fill each leaf with one face color, darken the half past the midrib or under a neighbour, add 1-px veins one step off the face.
