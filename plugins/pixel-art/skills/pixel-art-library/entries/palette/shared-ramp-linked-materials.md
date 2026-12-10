---
id: palette/shared-ramp-linked-materials
type: rule
title: Reuse the exact same hexes for materials that should read as related
scope:
  kind: [character, creature, scene]
  view: any
  material: any
  colors: [8, 49]
  size: [64, 375]
  not_for:
    - materials that must separate from each other at a glance
topic: [palette, ramp]
method: [index-buffer, hand-grid]
numbers:
  - v: "skin and bone share the same 4 hexes"
    basis: measured
  - v: "one olive #a3a324 serves skin, brass, snout and hide"
    basis: measured
  - v: "one cream L .86-.89: cloud, peaks, sheep"
    basis: measured
evidence:
  - look: "skull in the face's pale blue-grey ramp"
sources: [ref-017, ref-041, ref-027]
failure_modes:
  - "Near-duplicate ramps per material inflate the palette and split the theme."
---
Give linked materials (a face and its skull trophies, skin and brass) one shared ramp; let shape and texture tell them apart.
