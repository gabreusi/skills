---
id: spacing/feet-anchored-pivot
type: rule
title: Pivot squash and bob on the feet; grounded frames keep the same bottom row
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [idle, run, attack]
  colors: [5, 24]
  size: [16, 46]
  not_for:
    - "fliers"
topic: [spacing, readability]
method: [frame-by-frame]
numbers:
  - v: "dash: bottom row y 105 in every grounded frame"
    basis: measured
  - v: "idle: top bob 1 px, bottom 0"
    basis: measured
  - v: "staff slam: top moves 14 px, bottom 0"
    basis: measured
evidence:
  - look: "head shifts 1 px, feet fixed"
sources: [ref-132, ref-074, ref-112]
failure_modes:
  - "Center scaling lifts the feet; sliding."
---
Scale and bob around the feet: while a foot is planted, its pixels and the silhouette's bottom row stay identical; only rows above move.
