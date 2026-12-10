---
id: fx/bolt-redrawn-thick-to-thin
type: rule
title: "Redraw a lightning bolt as a new path every frame, thick to thin"
scope:
  kind: [effect]
  view: any
  material: [emissive]
  motion: [impact]
  colors: [8, 16]
  size: [40, 90]
  not_for:
    - "sustained arcs such as a shield hum"
topic: [fx, timing]
light: [emissive]
method: [procedural, frame-by-frame]
numbers:
  - v: "3 drawings: 2-4 px tapered, 1-2 px lighter, 1 px; 80, 80, 110 ms"
    basis: measured
  - v: "4-7 vertices, jitter up to half the gap; overlap under 30%"
    basis: target
evidence:
  - look: "thin frame: 1-px cyan zigzag, new path, same two endpoints"
sources: [ref-082]
failure_modes:
  - "A moved or tweened bolt reads as a sliding wire."
---
Between fixed endpoints draw a fresh jittered polyline each frame: 2-4 px with tapered tips, then 1-2 px in the light step, then 1 px held longest.
