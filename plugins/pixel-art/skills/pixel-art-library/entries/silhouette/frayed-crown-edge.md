---
id: silhouette/frayed-crown-edge
type: rule
title: Fray only the outer third of a silhouetted crown, along the frond direction
scope:
  kind: [scene, prop]
  view: any
  material: [foliage]
  colors: [11, 24]
  size: [14, 52]
  not_for:
    - lit canopies (see form/canopy-from-valued-lobes)
topic: [silhouette, cluster]
light: [backlight, dusk]
method: [hand-grid, procedural]
numbers:
  - v: "sky holes 1-3 px in the outer third; spikes 1-2 px along fronds; about 50% singletons on the edge"
    basis: measured
evidence:
  - look: "solid core; holes and spikes only near the rim"
sources: [ref-042]
failure_modes:
  - "Holes and spikes not aligned to fronds make a fuzzy blob."
---
Fill the crown solid first, then punch small sky holes and push short spikes outward along each frond, only in its outer third. The core stays one mass.
