---
id: cycle/sink-under-fixed-surface-layer
type: rule
title: Sink a figure into water by translating its layer under a fixed surface, clipped and eased
scope:
  kind: [character, creature]
  view: any
  material: [water]
  motion: [idle, secondary]
  colors: [16, 36]
  size: [56, 124]
  not_for:
    - "splashy entries"
topic: [cycle, spacing]
method: [modular-cutout, frame-by-frame]
check: "Head mask identical up to translation across frames."
numbers:
  - v: "steps 4, 13, 13, 9 px (10/33/33/23% of travel), then mirrored"
    basis: measured
evidence:
  - look: "head cut at the waterline, same shape as frame 0; eyes under the surface turned saturated blue"
sources: [ref-006]
failure_modes:
  - "Shrinking or redrawing the head changes its shape."
---
Move the whole bust layer down in eased steps under a static water layer, clip at the waterline, and redraw only the ripple contour each frame.
