---
id: aa/sparse-skyline-aa
type: rule
title: Anti-alias a landscape skyline sparsely - one mixed pixel every 2-4 steps, not every step
scope:
  kind: [scene]
  view: any
  material: [ground, stone, building]
  colors: [22, 60]
  size: [134, 375]
  not_for:
    - "sprite outlines (aa/inner-step-pixel)"
topic: [aa, outline]
method: [hand-grid]
numbers:
  - v: "about 15 grey-violet pixels on the left ridge, one per 2-4 steps"
    basis: measured
  - v: "roof 1:1 stair with one cream step inside; peaks against sky unsoftened"
    basis: measured
evidence:
  - look: "grey-violet pixels at irregular steps, rows 46-80"
sources: [ref-035, ref-027]
failure_modes:
  - "A uniform halo on every step blurs the ridge."
---
On a 1:1 ridge, place an occasional pixel between land and sky in value and hue; leave most steps hard, and soften only key diagonals such as roofs.
