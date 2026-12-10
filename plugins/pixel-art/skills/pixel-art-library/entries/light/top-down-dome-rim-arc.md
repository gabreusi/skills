---
id: light/top-down-dome-rim-arc
type: rule
title: Light a top-down head from above with a rim arc on the dome's top, not a center spot
scope:
  kind: [character]
  view: [three-quarter, top-down]
  material: any
  colors: [10, 22]
  size: [17, 37]
  not_for:
    - "side views with a side key"
topic: [light, shading]
light: [key-top]
method: [hand-grid, frame-by-frame]
numbers:
  - v: "5-step skin ramp, L 0.43 to 0.94; top step only on the rim"
    basis: measured
evidence:
  - look: "pale yellow 1-px arc on rows 5-7 over a yellow-green disk, green below"
sources: [ref-138]
failure_modes:
  - "A centered spot reads as a front light and flattens the dome."
---
Put the brightest step as a thin arc along the dome's upper rim, a lighter disk inside it, and darker bands toward the face.
