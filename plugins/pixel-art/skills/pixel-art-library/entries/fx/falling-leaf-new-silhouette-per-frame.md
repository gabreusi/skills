---
id: fx/falling-leaf-new-silhouette-per-frame
type: rule
title: Tumble a falling leaf by redrawing its silhouette every frame as it drifts down
scope:
  kind: [effect, scene]
  view: any
  material: [foliage]
  motion: [loop, secondary, spin]
  colors: [36, 81]
  size: [144, 324]
  not_for:
    - "leaf bursts from an impact"
topic: [fx, spacing]
method: [frame-by-frame, procedural]
numbers:
  - v: "wedge, flat sliver, hook in turn; one dark tone, unlined"
    basis: measured
  - v: "redrawn on ones, 70 ms"
    basis: measured
evidence:
  - look: "dark wedge leaf over the pale blue peak"
  - look: "frame 3: lower right, a thin hook"
sources: [ref-032]
failure_modes:
  - "A rotated fixed sprite reads as a spinning card."
---
Give each leaf a new flat, edge-on or curled shape every frame as it drifts down and sideways.
