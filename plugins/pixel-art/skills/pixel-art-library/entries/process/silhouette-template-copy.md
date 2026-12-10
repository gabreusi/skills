---
id: process/silhouette-template-copy
type: rule
title: Draw each icon family's silhouette once, copy it to every member and state, change only the inside
scope:
  kind: [icon, ui, item]
  view: any
  material: any
  colors: [10, 76]
  size: [9, 60]
  not_for:
    - members whose shape is their identity
topic: [process, readability]
method: [modular-cutout, hand-grid]
numbers:
  - v: "5 circles and 3 tiles with 0-px mask differences"
    basis: measured
  - v: "hearts on exact 10- and 20-px pitches; states by recolor"
    basis: measured
evidence:
  - look: "ten 9x8 hearts on one mask: full ones red with a white pixel, a half one, empty ones dark wine"
sources: [ref-028, ref-025]
failure_modes:
  - "Redrawn silhouettes drift and the set looks uneven."
---
Make one mask per family (circle, tile, heart), outline it once, copy it for every member and state, and repaint only the interior.
