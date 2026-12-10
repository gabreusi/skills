---
id: form/mist-puffs-interior-arcs
type: rule
title: Build spray mist from flat pale bands, separating puffs with a 1-px arc one step darker, no outline
scope:
  kind: [scene, effect]
  view: any
  material: [fog, cloud, water]
  colors: [27, 60]
  size: [40, 105]
  not_for:
    - small sprites where the arcs merge into noise
topic: [form, outline]
light: [diffuse]
method: [vector-raster, paint-downscale]
numbers:
  - v: "2-3 pale blue values; puff arcs 1 px, one step darker"
    basis: measured
evidence:
  - look: "pale blue mist above dark canopy; puffs parted by thin curved lines a step darker"
sources: [ref-063]
failure_modes:
  - "An outline around the mist makes it a solid."
---
Fill the mist in 2-3 flat pale steps; draw each puff's edge as a 1-px arc one step darker inside the mass.
