---
id: fx/blur-wings-unoutlined
type: rule
title: Draw fast-beating wings as 2-3 overlapping unoutlined light shapes, cycling every frame
scope:
  kind: [creature]
  view: any
  material: any
  motion: [loop]
  colors: [6, 12]
  size: [21, 46]
  not_for:
    - "slow flappers: draw full wing poses"
topic: [fx, timing]
method: [frame-by-frame]
numbers:
  - v: "3 wing drawings x 80 ms; body steps 1 px per 240 ms, bob 2 px"
    basis: measured
evidence:
  - look: "wings as cyan, mid-blue and dark-blue blades, no outline; body solid near-black"
sources: [ref-146]
failure_modes:
  - "Outlined blur wings read as solid extra limbs."
---
Leave the body a solid darkest-tone mass with slow 1 px steps; redraw the wings each frame as lighter, unoutlined overlapping blades.
