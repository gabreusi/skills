---
id: texture/sand-ripple-strokes-by-depth
type: rule
title: Texture near sand with wiggly horizontal ripple strokes that grow toward the viewer
scope:
  kind: [scene]
  view: [perspective]
  material: [sand]
  colors: [4, 7]
  size: [116, 259]
  not_for:
    - rock, which needs angular clusters
topic: [texture, depth]
method: [procedural, vector-raster]
numbers:
  - v: "strokes 3-5 px wide, 1 px tall far; 8-15 wide, 1-2 tall near"
    basis: measured
  - v: "1-px vertical wiggle every 3-6 px"
    basis: measured
evidence:
  - look: "bottom third: tan and cream wavy strokes, 8-15 px long, no crest lines"
sources: [ref-123]
failure_modes:
  - "Equal-size ripples flatten depth; noise reads as speckle."
---
Fill the near ground with horizontal strokes in two neighbour tones, each with a 1-px step every few pixels; size them by distance and merge lone pixels into strokes.
