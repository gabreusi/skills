---
id: light/relight-by-recolor
type: rule
title: Make lighting variants by recoloring one region map, never by redrawing the shape
scope:
  kind: [item, prop, character, scene]
  view: any
  material: any
  colors: [8, 103]
  size: [18, 609]
  not_for:
    - lights that move cast shadows
topic: [light, process]
method: [index-buffer, palette-animation]
check: "Footprint and bounding box identical across light states."
numbers:
  - v: "5 states (off, key, fill, rim, all) on one 517-px footprint"
    basis: measured
  - v: "scene variant: lights remapped, darks kept; 67% of px 1-to-1"
    basis: measured
evidence:
  - look: "all lights on; apple-f15 has key only, same pixels"
  - look: "same pixels as face.png; cyan rim now pink"
sources: [ref-099, ref-059]
failure_modes:
  - "Redrawn states drift in silhouette between lights."
---
Store each region once as an index map; per light state (key, fill, rim, all, or a new act) assign ramp indices per region, keeping every pixel; leave the darks alone.
