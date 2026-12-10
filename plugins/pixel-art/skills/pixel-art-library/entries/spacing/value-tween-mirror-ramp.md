---
id: spacing/value-tween-mirror-ramp
type: rule
title: Move a pixel to its neighbour by fading it down a palette ramp while the neighbour climbs it
scope:
  kind: any
  view: any
  material: any
  motion: [sub-pixel, idle]
  colors: [15, 73]
  size: [22, 90]
  not_for:
    - "eyes and other feature clusters"
topic: [spacing, ramp]
method: [subpixel-recolor]
numbers:
  - v: "k in-between steps: k+3 frames (3 steps, 6 frames x 100 ms)"
    basis: measured
  - v: "plate light/dark edge px sit on the middle grey for 1 frame"
    basis: measured
evidence:
  - look: "breastplate px (15,14), (17,18) middle grey between light and dark areas; dark on f07, light on f09"
sources: [ref-149]
failure_modes:
  - "A ramp under 2 in-betweens gives a crossfade, not motion."
---
Old pixel: full, full, in-betweens light to dark, gone; new pixel the mirror. Use only existing palette steps.
