---
id: spacing/joint-bulge-column-tween
type: rule
title: Bend a knee out 1 px by growing a new column - 2 px a frame early, 3 px on the key, out in 2 steps
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [idle, sub-pixel]
  colors: [33, 73]
  size: [40, 90]
  not_for:
    - "a whole column popping in one frame"
topic: [spacing, silhouette]
method: [frame-by-frame]
numbers:
  - v: "new column: 0, 2 px (frame 5), 3 px (frames 6-10), 2, 0"
    basis: measured
  - v: "1 px on the other side of the bend 1 frame earlier (frame 4)"
    basis: measured
evidence:
  - look: "knee col 60: 2 px (rows 45-46); f04 none, f06 3 px (rows 45-47)"
sources: [ref-149]
failure_modes:
  - "A full column in one frame jars."
---
Start the bulge a frame before the drop, finish it on the key, and remove it in two steps after the rise.
