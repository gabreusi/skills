---
id: palette/single-ramp-whole-figure
type: rule
title: In 4-5 colors, map every material of a figure to one shared hue-shifted ramp
scope:
  kind: [character]
  view: any
  material: any
  style: [low-color]
  colors: [4, 9]
  size: [128, 288]
  not_for:
    - "cool moods: keep the rule, change the hue path"
topic: [palette, ramp]
method: [paint-downscale, index-buffer]
check: "Palette equals the ramp; no AA colors outside it."
numbers:
  - v: "L 0.0 / 0.27 / 0.53 / 0.78 / 1.0; hue 320 to 30 to 70; C peak 0.20 at the middle"
    basis: measured
  - v: "4 colors: cloth from white, skin from orange, hair from red"
    basis: measured
evidence:
  - look: "skin, hair, gown on one 5-step ramp"
  - look: "white skirt, orange legs, red shadows"
sources: [ref-047, ref-046]
failure_modes:
  - "Own hues per material break the unity; quantized skin bands."
---
Shade skin, hair and cloth on the same 4-5 steps in ramp order, each from its own base step; separate materials by which steps dominate, not by hue.
