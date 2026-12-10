---
id: dither/no-tonal-checker-on-sprites
type: anti-pattern
title: Do not blend shading tones with a checker on a small sprite
scope:
  kind: [item, prop, character, creature]
  view: any
  material: any
  colors: [11, 24]
  size: [24, 64]
  not_for:
    - 2-4 color palettes, where dither makes the only mid tones
topic: [dither, shading]
method: [index-buffer, hand-grid]
check: "checker share above 0.06 on a sprite with no texture material declared"
numbers:
  - v: "checker share 0.313 before cleanup, 0.055 after"
    caveat: "2x2 two-color windows over the bag's fg px"
    basis: measured
evidence:
  - look: "checker at a belly ramp step"
sources: [ref-087]
failure_modes:
  - "Checker on a small sprite reads as noise at 1x."
---
Shade with hard ramp steps. Use a pattern only as a declared material texture (writing, mottled metal) with its own rhythm.
