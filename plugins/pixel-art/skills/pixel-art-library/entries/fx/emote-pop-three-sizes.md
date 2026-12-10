---
id: fx/emote-pop-three-sizes
type: rule
title: Pop an emote icon in three growing sizes, then cut it in one frame
scope:
  kind: [effect]
  view: any
  material: any
  motion: [loop, emote]
  colors: [3, 6]
  size: [5, 9]
  not_for:
    - effects that fade or drift away
topic: [fx, timing]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "a few px, then 5x7, then 9x8; 100 ms each"
    basis: measured
  - v: "about 40%, 60%, 100% of final size; flat accent, no outline"
    basis: target
evidence:
  - look: "top: 5x7 red heart at cols 23-27, rows 58-64; bottom: 9x8 heart, flat red on black"
sources: [ref-046]
failure_modes:
  - "A tweened or outlined icon reads as a UI sticker, not a beat."
---
Draw the icon at about 40%, 60% and full size on three frames, hold the last, then remove it outright.
