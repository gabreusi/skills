---
id: depth/parallax-speed-tracks-value
type: rule
title: Scroll each layer by a depth factor and give faster layers brighter colors
scope:
  kind: [scene]
  view: [side]
  material: any
  colors: [13, 60]
  size: [64, 960]
  motion: [scroll]
  not_for:
    - top-down rooms
topic: [depth, spacing]
method: [procedural]
numbers:
  - v: "farthest layer moves about 0.3 of the nearest layer's amplitude"
    basis: measured
  - v: "0, 1.2, 1.9, 9, 26, 85 px/frame; sky and far peak at 0"
    basis: measured
evidence:
  - look: "dark square barely moved, white square farthest out"
sources: [ref-111, ref-061]
conflicts:
  - "ref-061: near layers darkest"
failure_modes:
  - "Rounding each layer apart every frame makes slow layers jitter."
---
Offset each layer by camera x times its factor (0 UI, <1 behind, >1 in front); faster layers brighter. Keep float positions, round once per frame.
