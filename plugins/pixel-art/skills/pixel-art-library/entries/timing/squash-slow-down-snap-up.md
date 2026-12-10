---
id: timing/squash-slow-down-snap-up
type: rule
title: Sink into a squash slowly and spring up 2.5x faster, with a held 1-px overshoot
scope:
  kind: [creature, character]
  view: any
  material: any
  motion: [idle, jump]
  colors: [6, 13]
  size: [33, 73]
  not_for:
    - attack wind-ups (timing/anticipation-opposite-accelerating)
topic: [timing, spacing]
method: [frame-by-frame]
numbers:
  - v: "down 10 frames 1,1,1,1,1,2,2,2,1,1 px (400 ms); up 4 frames 1,3,3,6 px (160 ms)"
    basis: measured
  - v: "crown 1 px over rest, held 80 ms (2x) before the loop"
    basis: measured
evidence:
  - look: "squash key: navy bean about 48 wide x 36 tall, flipper tips curled up, eye 5x4"
  - look: "stretch key: narrow, beak tilted up, eye 5x9 tall, feet on the same row"
sources: [ref-044]
failure_modes:
  - "Equal down and up durations read as breathing, not a spring."
---
Ease the crouch in and out over about 10 frames, snap up in 4 accelerating ones, deform the features too, and keep the feet row fixed.
