---
id: outline/no-l-corners
type: anti-pattern
title: L-corners and doubled pixels in 1-px lines
scope:
  kind: any
  view: any
  material: any
  colors: [18, 39]
  size: [16, 80]
  not_for:
    - deliberate 2-px strokes such as bold UI frames
topic: [line, outline]
method: [hand-grid, vector-raster]
check: "Flag stroke px with both a horizontal and a vertical stroke neighbour, and 2-px-thick runs."
numbers:
  - v: "cleanup removes about 30% of a rasterized stroke's px"
    basis: measured
evidence:
  - look: "the dirty line has a doubled corner pixel at every turn"
  - look: "same stroke cleaned to single steps"
sources: [ref-110]
failure_modes:
  - "Stroke rasterizers leave lumps that make lines heavy."
---
After rasterizing any line or contour, delete pixels that touch the stroke both sideways and vertically, and thin 2-px runs to 1 px.
