---
id: composition/hero-scale-contrast
type: rule
title: Make one instance of a repeated motif at least 3x taller than its kin
scope:
  kind: [scene]
  view: any
  material: any
  colors: [11, 24]
  size: [100, 225]
  not_for:
    - scenes whose focus is not one of the repeated motifs
topic: [composition, silhouette]
method: [vector-raster, procedural]
numbers:
  - v: "hero 60-80% of canvas height on a vertical third; kin 15-30% (112 px vs 20-30 px)"
    basis: measured
evidence:
  - look: "one tall palm on the right third over short kin"
sources: [ref-042]
failure_modes:
  - "Evenly sized trees read as a pattern with no focus."
---
When palms, pines or towers repeat, stand one on a vertical third at least three times the median height of the others.
