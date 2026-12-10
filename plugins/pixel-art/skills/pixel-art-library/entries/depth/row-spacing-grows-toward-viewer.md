---
id: depth/row-spacing-grows-toward-viewer
type: rule
title: Space repeated ground or water marks closer toward the horizon, wider toward the viewer
scope:
  kind: [scene]
  view: [perspective]
  material: [water, ground]
  colors: [11, 78]
  size: [134, 393]
  not_for:
    - top-down maps (uniform cells)
    - side-view parallax planes
topic: [depth, perspective]
method: [procedural, parametric-spec]
numbers:
  - v: "wave lines about 2 px apart at the horizon, 8-10 px at the bottom"
    basis: measured
  - v: "road dash gaps about 3, 6, 9 rows toward the viewer"
    basis: measured
evidence:
  - look: "the road's dashes and the gaps between them lengthen downward"
  - look: "wave strokes are short and flat near the top, longer lower down"
sources: [ref-109, ref-026]
failure_modes:
  - "Equal spacing reads as a wall or grid."
---
Grow mark length and gap with nearness (about x1.6 per step); draw wave lines one ramp step lighter than the water.
