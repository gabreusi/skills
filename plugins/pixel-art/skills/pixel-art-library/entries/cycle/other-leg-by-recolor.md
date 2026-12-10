---
id: cycle/other-leg-by-recolor
type: rule
title: Make the second step by swapping near and far limb tones on the same silhouette
scope:
  kind: [character]
  view: [side]
  material: any
  motion: [run]
  colors: [4, 9]
  size: [24, 64]
  not_for:
    - three-quarter views (the other leg changes shape)
    - quadrupeds
topic: [cycle, process]
method: [frame-by-frame, modular-cutout]
numbers:
  - v: "frames 8-15 within 2 outline px of frames 0-7"
    basis: measured
evidence:
  - look: "jump outline of frame 0 with near and far tones swapped"
sources: [ref-121]
failure_modes:
  - "Flipping the sprite turns the runner around."
---
Build the second half of the cycle from the first by exchanging near and far tones of arms and legs on the unchanged outline, touching at most a couple of contour pixels; never mirror.
