---
id: shading/icon-inner-rim-line
type: rule
title: On a glossy round icon, run a 1-px rim line 1-2 steps lighter just inside the shadow-side contour
scope:
  kind: [icon, item]
  view: any
  material: any
  colors: [34, 76]
  size: [15, 33]
  not_for:
    - matte subjects; one-column bounce on larger items (shading/reflected-light-column)
topic: [shading, light]
light: [key-top-left]
method: [hand-grid, parametric-spec]
numbers:
  - v: "line 1-2 ramp steps lighter than the shadow beside it, 4-7 px along the lower-right 1:1 diagonal"
    basis: measured
evidence:
  - look: "22-px disc: a 1-px mid-blue diagonal of 5 px just inside the lower-right outline, against navy shadow"
sources: [ref-028]
failure_modes:
  - "A rim as light as the lit side breaks the single light."
---
Inside the shadow-side contour of a glossy round icon, draw a short 1-px line one or two ramp steps lighter than the shadow next to it, along the diagonal.
