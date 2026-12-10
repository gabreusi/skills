---
id: light/metal-specular-budget
type: rule
title: Spend metal's near-white on one tiny cluster or 1-px stripe at the lit ridge
scope:
  kind: [item, prop, character, creature]
  view: any
  material: [metal]
  colors: [8, 22]
  size: [9, 72]
  not_for:
    - polished chrome, which needs more near-white
topic: [light, detail-density]
method: [hand-grid, parametric-spec]
numbers:
  - v: "8 of 1241 px near-white, one 2x3 cluster"
    basis: measured
  - v: "white plus orange accents <= 1.5% of the figure"
    basis: guard
evidence:
  - look: "2x3 white cluster on the bevel line"
  - look: "1-px white and orange columns on brass"
sources: [ref-091, ref-041]
failure_modes:
  - "Specular on every face reads as noise."
conflicts:
  - "five-pass-metal measured 1-3% at 8-14 colors on a sphere."
---
Put near-white only where the ridge faces the light most: a 2x3 cluster on a block, a 1-px stripe on a band.
