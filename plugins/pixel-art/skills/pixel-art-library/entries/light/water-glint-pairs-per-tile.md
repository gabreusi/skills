---
id: light/water-glint-pairs-per-tile
type: rule
title: Sparkle tiled water with 1-2 glints per tile, a pale core between cyan pixels
scope:
  kind: [tile, scene]
  view: any
  material: [water]
  colors: [8, 16]
  size: [16, 64]
  not_for:
    - fragmented glints, which read as noise
topic: [light, texture]
method: [procedural, hand-grid]
numbers:
  - v: "1-2 per 16 px tile; cyan h about 213, core L about .89"
    basis: measured
  - v: "far edge: 1-px pale line; corner flash 1-3 px"
    basis: measured
evidence:
  - look: "row 7 pale line; rows 12, 22, 28: 1-2 px pale cores, a cyan pixel each side"
sources: [ref-067]
failure_modes:
  - "Lone glint pixels look like dust."
---
Add glints last as single clusters: a 1-2 px pale core, one cyan pixel each side; line the far bank edge with 1 px of pale and flash its corners.
