---
id: form/hair-strand-bands
type: rule
title: Draw long hair as diagonal strand bands with 1-2 sheen clusters and unlined tendrils
scope:
  style: [anime]
  kind: [character]
  view: any
  material: [hair]
  colors: [11, 24]
  size: [120, 200]
  not_for:
    - small sprites, where hair is one or two masses
topic: [form, texture]
method: [vector-raster, hand-grid]
numbers:
  - v: "4 tones L 0.25-0.54; bands 2-4 px wide on 2:1-3:1 diagonals"
    basis: measured
  - v: "sheen 5x8 px, desaturated, L about 0.72"
    basis: measured
evidence:
  - look: "red bands in 4 tones, pink sheen, 1-px tendril curls on black"
sources: [ref-017]
failure_modes:
  - "Smooth ramps across the hair mass read as a helmet."
---
Lay the hair as long bands along the flow, dark to light, each 2-4 px wide; add one or two pale sheen clusters on lit strands and let loose tendrils run 1 px wide with no outline.
