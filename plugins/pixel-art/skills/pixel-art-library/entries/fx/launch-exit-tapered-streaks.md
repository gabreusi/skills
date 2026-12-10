---
id: fx/launch-exit-tapered-streaks
type: rule
title: Send a struck object off-screen as 1-3 tapered white diagonal streaks that shorten each frame
scope:
  kind: [effect]
  view: [side]
  material: any
  motion: [hit, impact]
  colors: [8, 16]
  size: [70, 160]
  not_for:
    - objects that stay on screen
topic: [fx, timing]
method: [vector-raster, procedural]
numbers:
  - v: "bands at about 1:1.1 slope, 1-px tails; 7 frames x 40 ms"
    basis: measured
evidence:
  - look: "three parallel white bands 2-12 px wide from top-left to x 100, row 108, tapering to 1-px ends over blue sky"
sources: [ref-036]
failure_modes:
  - "Antialiased or uniform-width streaks read as a ribbon."
---
Replace the launched object with streaks along its path, taper them to 1-px tails, and cut their length every frame until they vanish.
