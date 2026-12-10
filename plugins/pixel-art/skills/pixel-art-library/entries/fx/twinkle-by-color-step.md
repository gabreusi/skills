---
id: fx/twinkle-by-color-step
type: rule
title: Twinkle stars by swapping each one a ramp step per frame, out of phase
scope:
  kind: [effect, scene]
  view: any
  material: any
  motion: [loop]
  colors: [4, 24]
  size: [1, 5]
  not_for:
    - day skies
topic: [fx, timing]
light: [night]
method: [palette-animation, procedural]
numbers:
  - v: "4 frames x 120 ms = 480 ms; stars 1 px, 2x2 or 5-px plus"
    basis: measured
  - v: "animate 20-40% of the stars"
    basis: target
evidence:
  - look: "plus stars and 2x2 squares at different ramp steps"
  - look: "next frame: same shapes, each one step off"
sources: [ref-130]
failure_modes:
  - "Synced stars pulse as one."
---
Keep star shapes fixed; change only color, one step per frame, with a random phase per star.
