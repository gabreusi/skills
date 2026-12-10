---
id: palette/swap-slots-lightness-locked
type: rule
title: Make creature color variants by giving each swap slot a fixed lightness and only a new hue
scope:
  kind: [creature, character]
  view: any
  material: any
  colors: [10, 21]
  size: [30, 67]
  not_for:
    - "single-palette art"
topic: [palette, ramp]
method: [index-buffer, palette-animation]
numbers:
  - v: "8 fixed colors (eye, throat, outline, shadow) + 5 swap slots"
    basis: measured
  - v: "slot L .86 / .72 / .58 / .52 / .47, within .06"
    basis: measured
evidence:
  - look: "10 variants: same pixels, body in blue, green, magenta, olive; warm eye and throat fixed"
sources: [ref-060]
failure_modes:
  - "Rotating the source hue keeps its L and gives muddy variants."
---
Index the body to slots, pick a hue per variant, and set each slot's L to its target; keep the focal colors fixed.
