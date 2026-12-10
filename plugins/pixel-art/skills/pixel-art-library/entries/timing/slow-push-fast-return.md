---
id: timing/slow-push-fast-return
type: rule
title: Spend about two thirds of a loop on an eased push or lift and the rest on a fast return
scope:
  kind: [prop, creature]
  view: any
  material: any
  motion: [loop, secondary]
  colors: [14, 39]
  size: [35, 132]
  not_for:
    - "walk and run cycles"
topic: [timing, spacing]
method: [frame-by-frame]
numbers:
  - v: "lift 17 frames eased, apex held 2, fall 6 (24 x 40 ms)"
    basis: measured
  - v: "sway 11 frames out, 6 back (17 x 83 ms); under 1 px at extremes, 6 px mid"
    basis: measured
evidence:
  - look: "apex: hat lifted clear of the still frog"
  - look: "frond at its slow right extreme, upright"
sources: [ref-022, ref-031]
failure_modes:
  - "Equal out and back reads mechanical; the gag goes flat."
---
Ease the push out over about 65-70% of the frames, hold the extreme briefly, then snap back in the remaining third.
