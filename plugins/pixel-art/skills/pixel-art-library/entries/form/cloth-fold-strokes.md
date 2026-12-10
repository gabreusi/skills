---
id: form/cloth-fold-strokes
type: rule
title: Draw cloth folds as a few long strokes along the pull, not as shaded tubes
scope:
  kind: [character]
  view: any
  material: [cloth]
  colors: [10, 42]
  size: [46, 235]
  not_for:
    - figures under about 48 px
topic: [form, shading]
method: [hand-grid, parametric-spec]
numbers:
  - v: "1-2 fold curves in the shadow tone, slopes 2:1, 1:1, 1:2, 1:3 in order"
    basis: measured
  - v: "light streaks 1-2 px thick, 6-15 px long, on the lit side of each fold"
    basis: measured
evidence:
  - look: "one dark plum fold curve, monotonic steps"
  - look: "sage fold streaks run along the stride of the trousers"
sources: [ref-056, ref-002]
failure_modes:
  - "Bands following the outline read as pillows."
---
Run each fold from where the cloth is pulled: a dark curve on flat pastel cloth, or short light streaks on the lit side of folds on ramped cloth.
