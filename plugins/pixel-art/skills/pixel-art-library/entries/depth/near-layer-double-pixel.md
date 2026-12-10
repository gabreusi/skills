---
id: depth/near-layer-double-pixel
type: rule
title: Draw the nearest layer at 2x pixel size and the far layers at 1x
scope:
  kind: [scene]
  view: any
  material: any
  colors: [18, 39]
  size: [86, 192]
  not_for:
    - "single sprites; mixing scales inside one layer"
topic: [depth, detail-density]
method: [index-buffer, vector-raster]
check: "Every 2x2 block of the near layer is one color, on even coordinates."
numbers:
  - v: "near frond in 2x2 cells, far frond and water at 1x"
    basis: measured
  - v: "median cluster 4+ in the 2x layer, 3+ overall"
    basis: target
evidence:
  - look: "left: far frond in 1-px teal lobes; right: near frond in 2x2 green blocks"
sources: [ref-031]
failure_modes:
  - "Interpolated or odd-aligned upscales smear the cells."
---
Render the nearest layer at half size, upscale it 2x by nearest neighbour onto even coordinates; keep 1-px detail for far layers.
