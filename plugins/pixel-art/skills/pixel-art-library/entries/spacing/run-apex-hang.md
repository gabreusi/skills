---
id: spacing/run-apex-hang
type: rule
title: Hold the run's apex two frames, drop fast into contact, snap up on the push-off
scope:
  kind: [character, creature]
  view: [side]
  material: any
  motion: [run]
  colors: [4, 9]
  size: [24, 64]
  not_for:
    - walks, which this sheet did not measure
topic: [spacing, timing]
method: [frame-by-frame]
numbers:
  - v: "head dy per frame 0, +1, +1, +3, +1, +1, -2, -5"
    basis: measured
  - v: "bob 7 px on a 37 px body (19%)"
    basis: measured
evidence:
  - look: "guide line drops over frames 2-6, jumps back at 7-8"
sources: [ref-121]
failure_modes:
  - "Even spacing kills the hang; look for a 2-frame hold at the top."
---
Space the body unevenly: hang at the top for two frames, fall in small steps with one big drop into contact, settle at recover, then rise in two quick frames.
