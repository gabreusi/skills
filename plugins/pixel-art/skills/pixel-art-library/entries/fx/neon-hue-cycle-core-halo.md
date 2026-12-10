---
id: fx/neon-hue-cycle-core-halo
type: rule
title: Draw neon as a 2-px light core with a 1-px dark halo; animate by cycling the core's hue
scope:
  kind: [prop, effect, scene]
  view: any
  material: [emissive]
  motion: [loop]
  colors: [73, 163]
  size: [88, 198]
  not_for:
    - "soft glow halos of several px"
topic: [fx, light, timing]
light: [emissive, night]
method: [palette-animation, vector-raster]
numbers:
  - v: "core L about 0.9; halo L about 0.19 both sides"
    basis: measured
  - v: "6-8 hues, 100-200 ms per step; one accent fixed"
    basis: measured
evidence:
  - look: "cyan 2-px tubes, dark 1-px edge"
  - look: "same tube pixels now pink-red; heart still pink"
sources: [ref-005]
failure_modes:
  - "A blurred glow halo breaks the crisp tube."
---
Stroke a 2-px light core ringed by 1 px of near-black; loop by recoloring the core through hues, pixels fixed, one accent constant.
