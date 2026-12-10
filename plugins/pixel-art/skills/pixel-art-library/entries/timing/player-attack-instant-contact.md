---
id: timing/player-attack-instant-contact
type: rule
title: Player attacks cut from idle to full extension; recovery takes longer
scope:
  kind: [character]
  view: [side]
  material: any
  motion: [attack]
  colors: [7, 15]
  size: [26, 58]
  not_for:
    - "enemy attacks: they need a wind-up"
topic: [timing, spacing]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "frame 1 moves the centroid 13.4 px (34% of 39 px)"
    basis: measured
  - v: "3 strike, 4 recovery at 100 ms; idle 300 + 400 ms"
    basis: measured
  - v: "top dips 6 px on contact, 9 deepest; feet y fixed"
    basis: measured
evidence:
  - look: "#0 idle; #1 lunge, smear; #4-7 return"
sources: [ref-069]
failure_modes:
  - "Overshoot idle by 1 px; 2+ reads as a stumble."
conflicts:
  - "wind-up first: timing/attack-anticipate-strike-recover"
---
Cut from idle to the contact pose in one frame, drop the body, then spend more frames on recovery.
