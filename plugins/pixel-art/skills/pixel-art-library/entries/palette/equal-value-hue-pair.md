---
id: palette/equal-value-hue-pair
type: rule
title: Separate two large materials by opposite hue at equal value, in clumps
scope:
  kind: [scene]
  view: any
  material: any
  colors: [16, 49]
  size: [86, 375]
  not_for:
    - small sprites, which need value contrast
topic: [palette, texture]
method: [paint-downscale, procedural]
numbers:
  - v: "main tones within 0.03 L and 180-200 deg apart (#91512b L 0.503 vs #3d6ca0 L 0.522)"
    basis: measured
  - v: "far peaks within .04 L, hues about 50 deg apart (violet 286, blue 236)"
    basis: measured
evidence:
  - look: "rust and blue at one value; 1-px mixing reads as static"
sources: [ref-033, ref-027]
failure_modes:
  - "1-px alternation of equal-value hues turns to noise at 1x."
conflicts:
  - "two far rock planes need only about 50 deg (ref-027)"
---
Give the two materials (meadow and flowers, sand and sky) the same value and opposite hues; where they meet, mix them in 2-3 px clumps, never pixel by pixel.
