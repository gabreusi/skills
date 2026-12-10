---
id: fx/hit-flash-palette-swap
type: rule
title: Flash a hit sprite by swapping its palette to the lightest color or to black, same pixels
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [hit]
  style: [8-bit, low-color]
  colors: [8, 16]
  size: [11, 24]
  not_for:
    - big scene-wide cuts (fx/value-rank-inverted-flash)
topic: [fx, palette]
method: [palette-animation]
numbers:
  - v: "light swap for 1-3 frames, or black for 1 frame"
    basis: measured
evidence:
  - look: "frame 37: 16-px enemy all black; frame 38: normal colors"
  - look: "punched enemy recolored pale peach and tan"
sources: [ref-036]
failure_modes:
  - "Redrawing the flash frame changes the silhouette and reads as a new pose."
---
Keep the sprite's pixels; for 1-3 hit frames map every color to the scene's lightest tone, or to black for one frame, then restore.
