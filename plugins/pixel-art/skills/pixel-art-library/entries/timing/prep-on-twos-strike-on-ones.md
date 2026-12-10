---
id: timing/prep-on-twos-strike-on-ones
type: rule
title: Time a cinematic strike with preparation on twos and fours, a long hold, then the strike on ones
scope:
  kind: [character, effect]
  view: any
  material: any
  motion: [attack]
  colors: [20, 43]
  size: [134, 300]
  not_for:
    - "player input attacks (timing/player-attack-instant-contact)"
topic: [timing]
method: [frame-by-frame]
numbers:
  - v: "draw on 84-168 ms frames; 504 ms hold on the revealed blade"
    basis: measured
  - v: "slash crescent about 15 frames on ones (42 ms), changed share 0.15-0.49"
    basis: measured
  - v: "mean prep hold >= 2x the strike's"
    basis: guard
evidence:
  - look: "rows 1-2: hand draw at 84-126 ms labels; rows 4-5: pink crescent sweep frames all at 42 ms"
sources: [ref-052]
failure_modes:
  - "Uniform timing kills the beat."
---
Move the wind-up in steps held 2-4 frames, hold the last pose 500 ms or more, then run the strike and its effect on single frames.
