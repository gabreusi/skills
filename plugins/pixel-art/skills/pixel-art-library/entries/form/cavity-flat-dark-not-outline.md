---
id: form/cavity-flat-dark-not-outline
type: rule
title: Fill large cavities flat in a dark that is not the outline color, with warm-dark corners
scope:
  kind: [creature, item, prop]
  view: any
  material: [bone]
  colors: [7, 15]
  size: [37, 84]
  not_for:
    - "1-2 px dents: form/color-only-cavity"
topic: [form, shading]
method: [hand-grid, parametric-spec]
numbers:
  - v: "sockets about 10x5, navy L 0.256 vs black outline"
    basis: measured
evidence:
  - look: "flat navy sockets and nose hole, olive pixels at their corners, black contour"
sources: [ref-127]
failure_modes:
  - "Black sockets merge with the outline."
---
Fill sockets, nose and mouth gaps with the darkest step above the outline, unshaded, and soften only their corners with 1 desaturated warm-dark pixel.
