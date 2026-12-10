---
id: palette/chroma-in-the-darks
type: rule
title: Give every dark real chroma in its material's shadow hue; no pure black
scope:
  kind: any
  view: any
  material: any
  colors: [18, 40]
  size: [29, 64]
  not_for:
    - 2-4 color palettes
topic: [palette, ramp]
method: [index-buffer, parametric-spec]
numbers:
  - v: "colors below L 0.5 raised to C >= 0.13, L kept within +0.08 (#162249 C .074 -> #061e6d C .139)"
    basis: measured
  - v: "darkest L about 0.10 with C about 0.07 (#00001b)"
    basis: measured
evidence:
  - look: "darks after the hue pass: navy and plum instead of grey-black"
sources: [ref-097]
failure_modes:
  - "Rotating hue without raising chroma leaves the darks grey."
---
After shading, recolor each dark in place: keep its lightness, raise its chroma and turn it toward the material's shadow hue (blue-violet for cool, red for warm browns).
