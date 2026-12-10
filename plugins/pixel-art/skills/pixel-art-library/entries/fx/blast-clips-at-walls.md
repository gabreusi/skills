---
id: fx/blast-clips-at-walls
type: rule
title: "Clip an explosion at walls and floor; grow it only into open space"
scope:
  kind: [effect]
  view: any
  material: [fire]
  motion: [impact]
  colors: [6, 13]
  size: [29, 66]
  not_for:
    - "open-air blasts"
topic: [fx, composition]
light: [emissive]
method: [frame-by-frame, procedural]
numbers:
  - v: "left edge stays at the wall x for frames 0-8 while it grows to 40 px"
    basis: measured
evidence:
  - look: "fire mass flat against the left wall and floor, about 25x19, red rim only on its open side"
sources: [ref-083]
failure_modes:
  - "A full round fireball crossing a wall breaks the space."
---
Mask the fire by the wall and floor so its flat side lies on them, and push all growth into the open side.
