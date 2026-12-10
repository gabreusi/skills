---
id: texture/checker-line-as-fiber
type: rule
title: Texture a rope or a hair strand by alternating two adjacent dark tones pixel by pixel
scope:
  kind: [prop, character, scene]
  view: any
  material: any
  colors: [43, 96]
  size: [51, 114]
  not_for:
    - smooth materials and fills
topic: [texture, dither]
method: [hand-grid]
numbers:
  - v: "two tones about 0.05 L apart along a 1-2 px line"
    basis: measured
  - v: "checker 1-3% of the canvas"
    basis: target
evidence:
  - look: "1-px rope column alternating near-black and dark brown per row; hair right half with 1-px strand checkers in two rust tones"
sources: [ref-058]
failure_modes:
  - "Checker spread over a fill reads as noise."
---
Run a rope or a strand as a 1-2 px line whose pixels alternate between two adjacent dark tones; keep the checker on the line.
