---
id: texture/noise-only-on-rough-materials
type: rule
title: Allow 1-px noise and broken checker on wood, fur, hide and cloth seams; keep skin in clean clusters
scope:
  kind: [creature, character]
  view: any
  material: [wood, fur, leather, cloth, skin]
  colors: [4, 18]
  size: [64, 288]
  not_for:
    - small sprites, where noise reads as dirt
topic: [texture, cluster]
method: [hand-grid, paint-downscale]
check: "Orphans on the main material < 5 per 1000 px."
numbers:
  - v: "skin clusters >= 4 px; whole-figure orphans 10-25 per 1000"
    basis: target
  - v: "checker or scatter on 8-12% of fg px, cloth only"
    basis: target
evidence:
  - look: "mottled wood, maroon checker, clean outlines"
  - look: "scattered dark-red pixels only along the gown's seams"
sources: [ref-041, ref-047]
failure_modes:
  - "Noise on skin reads as grit."
---
Use a material map: scatter single pixels and broken checker only on rough materials or cloth seams; merge clusters under 3 px on skin.
