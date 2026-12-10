---
id: texture/grain-along-strata
type: rule
title: Orient rock grain and bands along one strata angle; merge specks into short dashes
scope:
  kind: [prop]
  view: any
  material: [stone]
  colors: [5, 10]
  size: [40, 100]
  not_for:
    - glass and sprites near 16 px, which drop grain
topic: [texture, cluster]
method: [hand-grid, procedural]
numbers:
  - v: "band widths 2-8 px, irregular; one angle per rock"
    basis: measured
  - v: "demo median cluster 1 is too noisy; orphans under 5 per 1000 px"
    basis: target
evidence:
  - look: "1-2 px dark specks and a pale band, all on the same diagonal"
sources: [ref-119]
failure_modes:
  - "Isotropic random speckle reads as noise, not stone."
---
Pick a strata angle per rock and lay every band, grain speck and crack along it; join loose pixels into 2-3 px dashes on that angle and keep them off the highlight bands.
