---
id: light/cast-shadow-shape-flicker
type: rule
title: Cut a cast shadow into a one-color wall in the ground color; flicker only its outline
scope:
  kind: [scene, effect]
  view: [front, side]
  material: any
  motion: [loop, flicker]
  colors: [8, 18]
  size: [39, 87]
  not_for:
    - "soft daylight shadows"
topic: [light, fx, timing]
light: [emissive, low-light]
method: [frame-by-frame, index-buffer]
numbers:
  - v: "5 drawings x 120 ms, 600 ms; 4-5 px edge bob, 2.5 px sway"
    basis: measured
evidence:
  - look: "candle, small bunny; on the plum wall a horned shadow in ground color"
sources: [ref-080]
failure_modes:
  - "Caster and shadow off one light ray read as a mistake."
---
Draw the shadow as its own shape on the caster's light ray, even a different silhouette; animate a flame only by redrawing that edge.
