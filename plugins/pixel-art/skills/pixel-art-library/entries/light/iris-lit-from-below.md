---
id: light/iris-lit-from-below
type: rule
title: Light an anime iris from inside, darkest under the lid and glowing at the bottom
scope:
  style: [anime]
  element: eye
  kind: [character]
  view: [front, three-quarter]
  material: any
  colors: [8, 60]
  size: [8, 64]
  not_for:
    - opaque round objects; eyes under 8 px
topic: [light, detail-density]
light: [emissive]
method: [hand-grid, parametric-spec]
numbers:
  - v: "4-5 steps 0.10-0.13 L apart, hue +90 deg top to bottom"
    basis: measured
  - v: "specular 3x2-4x3 near-white plus 1-2 px cyan"
    basis: measured
evidence:
  - look: "crimson top, yellow bottom, glow below"
  - look: "6-px iris, 3-4 steps navy to light blue; 2x2 white"
sources: [ref-097, ref-020]
failure_modes:
  - "On other round objects it looks hollow."
---
Shade the iris from dark under the lid to brightest at the bottom, rising in hue; add a pale glow below and a near-white specular.
