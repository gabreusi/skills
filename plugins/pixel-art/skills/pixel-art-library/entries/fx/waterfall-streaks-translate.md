---
id: fx/waterfall-streaks-translate
type: rule
title: Animate a waterfall as light streaks translated down a deep-blue column
scope:
  kind: [effect, tile]
  view: [side, top-down]
  material: [water]
  motion: [loop]
  colors: [8, 16]
  size: [16, 64]
  not_for:
    - wide misty falls
topic: [fx, cycle]
method: [procedural, frame-by-frame]
numbers:
  - v: "11 px column; 1-px streaks of random length; 8 x 100 ms"
    basis: measured
  - v: "demo redraws streaks: travel 0.3 px per cycle, flickers"
    basis: measured
evidence:
  - look: "white-cyan glints at the lip; 1-px streaks 5-25 rows long below"
sources: [ref-067]
failure_modes:
  - "Regenerated streaks flicker instead of falling."
---
Lay 1-px light streaks of varied length on the deep blue and move them down a fixed step per frame, wrapping; glints at the lip, foam at the foot.
