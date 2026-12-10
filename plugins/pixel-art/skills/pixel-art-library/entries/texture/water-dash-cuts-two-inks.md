---
id: texture/water-dash-cuts-two-inks
type: rule
title: In 2-4 colors, texture reflective water as dark 1-px-tall dash cuts, densest at the light seam
scope:
  kind: [scene]
  view: any
  material: [water]
  style: [1-bit, low-color]
  colors: [2, 4]
  size: [160, 320]
  not_for:
    - "over 4 colors: use a value step (read as stray lines in a 24-color test)"
topic: [texture, light]
light: [night]
method: [procedural]
numbers:
  - v: "runs 1 px tall, 2-20 px long, never identical"
    basis: measured
  - v: "median cluster size 1-3; large light masses at least 90% clean"
    basis: target
evidence:
  - look: "cream plane cut by black runs 1-2 px tall, 2-20 px long, densest at x 64-100 by the seam"
sources: [ref-001]
conflicts:
  - "texture/water-bands-with-dashes: 40+ colors, lighter dashes on flat bands"
failure_modes:
  - "Lone dark specks off a run read as dirt, not ripples."
---
Carve dark horizontal runs into the lit water, varied in length, denser toward the light/dark seam and the viewer; drop any dark single not on a run of 2+.
