---
id: readability/subpixel-tween-contrast-budget
type: anti-pattern
title: Do not colour-tween every edge; a few in-between pixels a frame, none on features
scope:
  kind: any
  view: any
  material: any
  motion: [sub-pixel, idle]
  colors: [15, 73]
  size: [22, 90]
  not_for:
    - "flat-colour idles with no ramp"
topic: [readability, spacing]
method: [subpixel-recolor]
check: "Count recoloured px per frame with the mask unchanged; flag over 8, or any on eyes."
numbers:
  - v: "60x60 figure: 1-8 tween px a frame"
    basis: measured
evidence:
  - look: "a few breastplate px on middle grey; eyes crisp"
sources: [ref-149]
conflicts:
  - "shade-band idles: cycle/idle-subpixel-recolor"
failure_modes:
  - "Blending everything reads as blurry AA."
---
Spend tweens on a few chosen edges; if a still frame looks blurred, remove tweens until it is crisp.
