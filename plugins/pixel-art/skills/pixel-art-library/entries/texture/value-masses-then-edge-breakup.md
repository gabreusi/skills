---
id: texture/value-masses-then-edge-breakup
type: rule
title: Block grass into flat value masses, then cut borders into tufts
scope:
  kind: [tile, prop, scene]
  view: any
  material: [grass]
  colors: [5, 36]
  size: [22, 682]
  not_for:
    - "smooth subjects such as slimes"
topic: [texture, form, cluster]
light: [key-top, key-top-right]
method: [procedural, stamp-cluster, hand-grid]
numbers:
  - v: "teeth 1-3 px wide, 2-5 px tall, no new colors; notan change < 10%"
    basis: target
  - v: "median cluster 8 px at 80 px, 1 px at 32 px"
    basis: measured
evidence:
  - look: "3 colors, borders cut into teeth"
  - look: "tufts cut the mass's border both ways, on rows 20 to 32"
sources: [ref-094, ref-092, ref-093, ref-064]
failure_modes:
  - "Per-pixel noise breaks masses."
---
Block in 2-3 flat masses of one ramp, then cut each border into tufts both ways in existing colors, along growth; keep clearings sparse.
