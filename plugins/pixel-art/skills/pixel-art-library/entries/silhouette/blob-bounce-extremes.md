---
id: silhouette/blob-bounce-extremes
type: rule
title: Bounce a cute blob through wide anticipation, tall launch and a half-height landing frame
scope:
  kind: [creature]
  view: [front]
  material: [slime]
  motion: [jump]
  colors: [10, 21]
  size: [23, 52]
  not_for:
    - "rigid or realistic bodies; squash-keeps-area"
topic: [silhouette, spacing]
method: [frame-by-frame]
numbers:
  - v: "rest 34x23, pre-jump 36x20, launch 30x28, landing 39x12"
    basis: measured
  - v: "12 drawings at 120 ms, 1300 ms period"
    basis: measured
evidence:
  - look: "blue slime flattened to about 39x12, eyes closed to lines"
sources: [ref-079]
conflicts:
  - "landing area -40% (468 vs 782 px): a cartoon exception to silhouette/squash-keeps-area"
failure_modes:
  - "Even timing with even steps reads floaty."
---
At landing draw one frame at about 0.5 height and 1.15 width with the eyes shut; launch at 0.85 width, 1.2 height.
