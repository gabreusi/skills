---
id: detail-density/far-instances-as-blobs
type: rule
title: Draw far members of a herd as 2-color blobs and let a flock merge into one light shape
scope:
  kind: [scene, creature]
  view: any
  material: any
  colors: [22, 60]
  size: [134, 375]
  not_for:
    - "a lone sprite with no nearer copy"
topic: [detail-density, depth, readability]
method: [hand-grid, stamp-cluster]
numbers:
  - v: "far 2 colors, 2-4 px; mid 3-4 colors, 8-12 px; near 6-8 colors, 25-35 px"
    basis: measured
  - v: "flock: one cream shape, 1-px gray heads, 2-4 strays at its edge"
    basis: measured
evidence:
  - look: "far sheep are 2-4 px cream blobs, each with a tan shadow pixel"
  - look: "a far flock merged into one cream mass plus a few strays"
sources: [ref-035, ref-027]
failure_modes:
  - "Far copies with faces and outlines become noise."
---
Cut each instance's colors and size by distance; far ones are blobs that read through nearer, detailed copies or through context.
