---
id: form/bubbles-as-rings-or-chunks
type: rule
title: Draw bubbles as hollow rings of about 5 px or small chunks, never lone pixels
scope:
  kind: [effect, scene]
  view: any
  material: [water, liquid]
  colors: [8, 45]
  size: [16, 256]
  not_for:
    - star fields, where a lone pixel is the motif
topic: [form, cluster]
method: [hand-grid, procedural]
numbers:
  - v: "rings about 5 px, 1-px wall; chunks 1-3 px"
    basis: measured
  - v: "failed test: lone bubble pixels read as dirt"
    basis: measured
evidence:
  - look: "stack of hollow ovals 4-5 px wide; 1-3 px plus-shaped chunks"
  - look: "failed: lone pale 1-px specks by one ring"
sources: [ref-067, briefs/the-listener-under-the-ice]
failure_modes:
  - "Lone bubble pixels read as dirt."
---
Give every bubble a shape: a hollow ring in the water's light step, or a solid chunk when fading; rise them in a column from a source.
