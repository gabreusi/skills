---
id: light/frame-ring-by-facing
type: rule
title: Shade a 1-px metal frame ring pixel by pixel from its outward normal against the light
scope:
  kind: [ui, item, icon]
  view: any
  material: [metal]
  colors: [10, 22]
  size: [11, 85]
  not_for:
    - frameless organic subjects
topic: [light, shading]
light: [key-top-right]
method: [parametric-spec, hand-grid]
check: "Lit-side ring px are lighter than the opposite ones."
numbers:
  - v: "N.L > .5 light gold; 0-.5 mid; -.5-0 bronze; below dark umber"
    basis: measured
evidence:
  - look: "1-px gold ring round a 17-px heart: light gold top-right with a white corner pixel, bronze and dark umber bottom-left"
sources: [ref-025]
failure_modes:
  - "Shading by distance from center pillows the frame."
---
Give each ring pixel one of four metal steps by how its outward normal faces the light; white on the single most lit corner; keep it 1 px on diagonals.
