---
id: form/bush-from-lit-lumps
type: rule
title: Build a bush mound from round lumps, each lit on its own top-left over a dark base
scope:
  kind: [prop, scene]
  view: any
  material: [foliage]
  colors: [16, 36]
  size: [67, 150]
  not_for:
    - sprites under 32 px
topic: [form, shading, cluster]
light: [key-top-left]
method: [stamp-cluster, procedural]
numbers:
  - v: "lumps 6-12 px; each edge broken into 2-3 px sub-clusters"
    basis: measured
evidence:
  - look: "rows 200-226: overlapping lumps, light green top-left, dark teal base; grey far plants behind"
sources: [ref-142]
failure_modes:
  - "One mass shaded as a single sphere has no leaf structure."
---
Overlap 6-12 px lumps; give each its own lit top-left and a dense dark base, then break lump edges into 2-3 px clusters. Right-way reference for form/canopy-from-valued-lobes.
