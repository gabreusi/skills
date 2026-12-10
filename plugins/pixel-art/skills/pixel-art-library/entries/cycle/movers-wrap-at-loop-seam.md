---
id: cycle/movers-wrap-at-loop-seam
type: rule
title: Move rigid sprites at a constant integer step and size the loop so each track exits or wraps at the seam
scope:
  kind: [scene, effect, vehicle]
  view: any
  material: any
  motion: [loop, scroll]
  colors: [8, 46]
  size: [180, 480]
  not_for:
    - character motion
topic: [cycle, spacing]
method: [procedural]
numbers:
  - v: "meteors +4,+4 px/200 ms, 36-frame loop, enter at edges or behind terrain"
    basis: measured
  - v: "train 3 px per frame, no easing, off-screen at both loop ends"
    basis: measured
  - v: "last-to-first change at most .02"
    basis: guard
evidence:
  - look: "rigid meteor on a 1:1 track"
  - look: "a 92x10 px train of 3 cars, halfway across at mid-loop"
sources: [ref-038, ref-030]
failure_modes:
  - "A mover still on screen at the seam pops."
---
Translate rigid sprites by a fixed vector per frame; size the loop so each track ends off-screen or wraps.
