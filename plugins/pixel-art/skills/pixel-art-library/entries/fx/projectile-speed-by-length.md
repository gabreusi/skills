---
id: fx/projectile-speed-by-length
type: rule
title: "Show projectile speed by length: round when slow, 3:1 to 7:1 when fast"
scope:
  kind: [effect]
  view: any
  material: [emissive]
  motion: [attack]
  colors: [18, 39]
  size: [6, 50]
  not_for:
    - "thrown props that tumble"
topic: [fx, spacing]
light: [emissive]
method: [frame-by-frame, parametric-spec]
numbers:
  - v: "slow ball 1:1, 8 px per frame; fast 3:1 to 7:1"
    basis: measured
  - v: "first fast frame a 70 px smear, 35 px next, then impact"
    basis: measured
evidence:
  - look: "bottom: 30x5 streak, red tail, orange body, yellow head"
sources: [ref-071]
failure_modes:
  - "Brightest at the tail reads as moving backward."
---
Stretch fast shots along their path, bands ordered tail to head with the brightest at the head; keep slow shots round.
