---
id: fx/shine-band-sweep
type: rule
title: "Sweep a shine as a white 1:1 band clipped inside the outline, fast in the middle"
scope:
  kind: [item, icon, ui]
  view: any
  material: any
  motion: [loop]
  colors: [4, 7]
  size: [16, 80]
  not_for:
    - "foliage or creatures; reads as a selection"
    - "cut gems (fx/facet-shine-sweep)"
topic: [fx, light]
method: [procedural, vector-raster]
numbers:
  - v: "4 x 80 ms; widths 3, 15, 41, 6 of 58 px"
    basis: measured
  - v: "rest 700 ms before the next sweep"
    basis: measured
evidence:
  - look: "4 bars: white band 6, 37, 6 px wide with 1:1 ends, never over the yellow frame"
sources: [ref-126]
failure_modes:
  - "A band over the outline makes the shape vanish."
---
Clip a white parallelogram to the interior and run it across in 4 frames, narrow, wide, widest, narrow; on shaded items sweep the lit half only.
