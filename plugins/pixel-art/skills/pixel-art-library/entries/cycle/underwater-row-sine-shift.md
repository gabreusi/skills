---
id: cycle/underwater-row-sine-shift
type: rule
title: Tint submerged art to the water's dark and wobble its rows by a 1-px sine
scope:
  kind: [scene, tile]
  view: [side, top-down]
  material: [water]
  motion: [loop]
  colors: [8, 16]
  size: [16, 64]
  not_for:
    - alpha tints, which add off-palette colors
topic: [cycle, palette]
method: [procedural, palette-animation]
numbers:
  - v: "row shift round(A sin(2 pi (y/L + t/8))), A 1 px; sway 0.9 px"
    basis: measured
  - v: "L 16 px is a default, not from the source"
    basis: target
evidence:
  - look: "under a pale 1-px surface line, a relief in 2-3 dim violet-greys"
sources: [ref-067]
failure_modes:
  - "Shifts over 1 px tear the shape."
---
Snap submerged art to a short ramp near the water's dark, then offset each row sideways by a 1-px sine that travels over the 8-frame loop.
