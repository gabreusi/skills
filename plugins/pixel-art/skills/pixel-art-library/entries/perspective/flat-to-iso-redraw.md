---
id: perspective/flat-to-iso-redraw
type: rule
title: Turn a flat design into an iso face by rotating 45 deg and halving height, then redraw details
scope:
  kind: [tile, prop, item]
  view: [isometric]
  material: any
  colors: [10, 21]
  size: [19, 87]
  not_for:
    - round wells or cylinders (ellipse rules missing)
topic: [perspective, process]
method: [parametric-spec, hand-grid]
numbers:
  - v: "rotate 45 deg, scale y 0.5, extrude; redraw any feature under 6 px"
    basis: measured
evidence:
  - look: "rotated skull tile broken into ragged clusters"
sources: [ref-101]
failure_modes:
  - "The transformed raster keeps orphans, broken features and wobbly edges."
---
Rotate the flat drawing, squash it, extrude the sides, then snap to the palette and redraw small features, the 2:1 edges and the outline by hand.
