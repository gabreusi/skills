---
id: process/sweep-strays-after-pose-redraw
type: anti-pattern
title: After quick attack redraws, sweep stray specks and tilt jaggies out
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [attack, hit]
  colors: [8, 16]
  size: [22, 48]
  not_for:
    - "redraw vs resample: process/redraw-deformed-poses"
topic: [process, cluster]
method: [frame-by-frame, hand-grid]
check: "Flag lone pixels outside listed eyes and rivets, per pose."
numbers:
  - v: "specks in frames 43, 54, 58; base clean"
    basis: measured
  - v: "orphans under 5 per 1000 fg px; turns 90 deg or flips only"
    basis: guard
evidence:
  - look: "1-px brown specks in the body, x 120-128, y 176-184"
sources: [ref-036]
failure_modes:
  - "Specks read as dirt."
---
After a fast pose redraw, fold role-less specks into their neighbour; redraw tilted parts with even steps.
