---
id: timing/hold-extremes-short-motion
type: rule
title: Run motion frames at one short time; hold extremes 3-5x longer
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  motion: [attack, jump, hit]
  colors: [6, 18]
  size: [13, 52]
  not_for:
    - "runs"
topic: [timing]
method: [frame-by-frame]
numbers:
  - v: "motion 80 ms per frame; rest 400 ms, extension 320 ms"
    basis: measured
  - v: "jump: 80 ms base, idle held 320-400 ms as repeated frames"
    basis: measured
  - v: "after a hit: 300-500 ms holds against 100 ms action frames"
    basis: measured
evidence:
  - look: "#0 400 ms, #1-#7 80 ms, #8 320 ms"
sources: [ref-081, ref-102, ref-096]
failure_modes:
  - "A smooth tween with no holds reads floaty."
---
Give moving frames one short time and spend timing on holds: rest and extremes 3-5 frames, motion 1.
