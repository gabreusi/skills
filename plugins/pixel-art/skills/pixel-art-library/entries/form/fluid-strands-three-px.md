---
id: form/fluid-strands-three-px
type: rule
title: Draw slime strands at least 3 px across, sagging; holes as outlined rings
scope:
  kind: [creature, prop, effect]
  view: any
  material: [slime]
  colors: [8, 16]
  size: [20, 90]
  not_for:
    - water, which breaks into drops
topic: [form, outline]
method: [vector-raster, hand-grid]
numbers:
  - v: "strand: outline, 1 px of color, outline; long 4-8 px stair runs"
    basis: measured
  - v: "holes: background rings 2-6 px, unshaded"
    basis: measured
evidence:
  - look: "3-4 strands between blobs, each black-green-black, sagging"
sources: [ref-086]
failure_modes:
  - "Strands under 3 px merge into black."
---
Sag each strand toward its middle and check its cross-section after outlining; show a hole as background inside an outlined ring.
