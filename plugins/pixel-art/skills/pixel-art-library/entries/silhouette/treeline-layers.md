---
id: silhouette/treeline-layers
type: rule
title: "Layer a forest: flat spiky band far, 2-tone trees mid, full trees near"
scope:
  kind: [scene]
  view: any
  material: [foliage]
  colors: [16, 37]
  size: [86, 405]
  not_for:
    - a tree as the hero subject
    - top-down maps
topic: [silhouette, depth, detail-density]
method: [procedural, vector-raster]
numbers:
  - v: "far band 1 color, L 0.16; tips 1 px wide, 2-8 px tall, 2-5 px apart at random"
    basis: measured
  - v: "mid firs: 2 greens in checker, only under 20 px tall"
    basis: measured
evidence:
  - look: "flat black band with 1-px spikes"
sources: [ref-033, ref-014]
failure_modes:
  - "Far-band detail, or even tips that read as a fence."
---
Far forest: one flat band topped by 1-px spikes of random height and spacing. Mid row: separate trees in 2 tones. Only the nearest trees get full form or a flat silhouette.
