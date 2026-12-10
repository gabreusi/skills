---
id: texture/bark-lumps-lit-half
type: rule
title: Texture a large trunk with two-tone lumps, warm points on the lit half only
scope:
  kind: [prop, scene]
  view: any
  material: [bark, wood]
  colors: [16, 36]
  size: [67, 253]
  not_for:
    - trunks under 32 px (drop the lumps)
topic: [texture, shading]
light: [key-top-left]
method: [hand-grid, procedural]
numbers:
  - v: "lumps 2-4 px, base L .38 h 21 vs plum L .31; outline L .24"
    basis: measured
  - v: "points 1-2 px L .46/.58, hue +10/+33, lit half only"
    basis: measured
evidence:
  - look: "4 passes: flats; red/plum lumps; tan points on the lit side; blue rim px"
sources: [ref-142]
failure_modes:
  - "Points on both halves or noise lumps flatten the trunk."
---
Shade the trunk lit and shadow first; then alternate 2-4 px lumps of base and shadow along its curve, add warm points on the lit half, and a cool rim last.
