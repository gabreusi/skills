---
id: spacing/ease-in-out-positions
type: rule
title: Place eased in-betweens on a cosine curve, rounded to whole pixels
scope:
  kind: any
  view: any
  material: any
  motion: [attack, loop]
  colors: [6, 12]
  size: [19, 42]
  not_for:
    - "machines (linear is fine); whole loops"
topic: [spacing, timing]
method: [procedural, frame-by-frame]
numbers:
  - v: "x_k = D*(1-cos(pi*k/N))/2; 85 px in 10 frames gives steps 0.5 to 28 to 1.5 px"
    basis: measured
  - v: "no two equal positions in a row inside the move"
    basis: guard
evidence:
  - look: "x line: short end steps, long middle"
sources: [ref-081]
failure_modes:
  - "Even steps (a sprite slid 3 px per frame) read mechanical."
---
For a move of D px over N frames, put frame k at D*(1-cos(pi*k/N))/2, rounded, so steps grow toward the middle and shrink into both ends.
