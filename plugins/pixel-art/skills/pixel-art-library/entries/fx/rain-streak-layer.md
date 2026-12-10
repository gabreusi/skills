---
id: fx/rain-streak-layer
type: rule
title: Rain as 1-px vertical streaks re-scattered every frame, with rare splash glints
scope:
  kind: [scene, effect]
  view: any
  material: [rain]
  motion: [loop]
  colors: [2, 75]
  size: [214, 480]
  not_for:
    - rain seen through glass
topic: [fx, cycle]
light: [night]
method: [procedural]
numbers:
  - v: "20-40 streaks/frame, 6-30 px, L .6-.98; rare 3x3 plus glints"
    basis: measured
  - v: "falls about 40 px per 60-ms frame"
    basis: measured
  - v: "2 inks: ~100 streaks 1-2 px wide, 2-9 px long, plus ~300 dots"
    basis: measured
evidence:
  - look: "grey 1-px streaks 10-30 px on dark teal; a white plus glint"
  - look: "top row: light streaks in new spots each frame"
sources: [ref-050, ref-001]
conflicts:
  - "2 inks: streaks respawn with no fall step"
failure_modes:
  - "Repeated columns or slow, dense streaks read as a curtain."
---
Scatter streaks at new x each frame, falling a constant step; add glints where rain lands.
