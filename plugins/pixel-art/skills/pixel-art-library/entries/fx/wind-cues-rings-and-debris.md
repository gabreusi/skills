---
id: fx/wind-cues-rings-and-debris
type: rule
title: Show wind with two-value spin rings, tumbling debris and a rolling floor dust wave
scope:
  kind: [effect, scene]
  view: [side]
  material: any
  motion: [loop]
  colors: [4, 9]
  size: [30, 66]
  not_for:
    - "the gust itself as a body: air stays invisible"
topic: [fx]
method: [procedural, frame-by-frame]
numbers:
  - v: "ring 1-2 px thick: near half light, far half dark"
    basis: measured
  - v: "dust wave about 40 px per 20-frame loop; specks 1-3 px"
    basis: measured
evidence:
  - look: "light/dark ring, flying leaf and clod"
sources: [ref-145]
failure_modes:
  - "Specks that never die pile up into permanent noise."
---
Draw air only through what it moves: ellipse rings around the blown object, leaves and debris crossing with wrap-around, 1-3 px specks living 1-2 drawings, a pale crescent rolling along the floor.
