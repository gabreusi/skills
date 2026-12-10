---
id: fx/color-only-flicker
type: rule
title: Animate small lights by recoloring fixed pixels, not moving them
scope:
  kind: [effect, prop, character]
  view: any
  material: any
  colors: [6, 43]
  size: [8, 121]
  motion: [sub-pixel, loop, flicker]
  not_for:
    - flames, whose shapes must move
topic: [fx, timing]
method: [palette-animation, subpixel-recolor]
numbers:
  - v: "embers step red, orange, yellow, orange, red in place: 6 drawings at 100 ms"
    basis: measured
  - v: "glint sweeps a repeated motif in 3-4 frames"
    basis: measured
  - v: "lantern: 2-color swap on 15 px, 280 ms period"
    basis: measured
evidence:
  - look: "white over the canopy, then cyan down portholes and wings"
sources: [ref-085, ref-087, ref-099, ref-106]
failure_modes:
  - "Moving the pixels instead reads as jitter."
---
Embers cycle through the flame ramp where they lie; a glint runs along a repeated motif, then the sprite rests; firelight from below toggles only the uplit highlight pixels.
