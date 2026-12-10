---
id: process/scene-passes-color-count
type: rule
title: Let a scene's color count grow with its detail, and check it at every step
scope:
  kind: [scene]
  view: any
  material: any
  colors: [14, 31]
  size: [171, 384]
  not_for:
    - single sprites
topic: [process, composition]
method: [index-buffer, parametric-spec]
numbers:
  - v: "7 colors at block-out, 27 when finished"
    basis: measured
evidence:
  - look: "block-out: flat slate masses, grey sky, a blue placeholder sign"
  - look: "structure pass: windows, wires, pole, door; no texture yet"
sources: [ref-075]
failure_modes:
  - "Early texture hides composition errors."
---
Start a scene in about a quarter of its final colors and add colors only with new detail; look at it at 1x before each addition, and leave texture until the light reads.
