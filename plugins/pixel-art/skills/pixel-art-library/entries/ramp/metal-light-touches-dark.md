---
id: ramp/metal-light-touches-dark
type: rule
title: Let metal highlights sit directly on dark steps, with no midtone between
scope:
  kind: [item, prop, character]
  view: any
  material: [metal]
  colors: [8, 14]
  size: [16, 64]
  not_for:
    - cloth and foliage, which want monotonic ramps
topic: [ramp, shading]
method: [hand-grid, vector-raster]
numbers:
  - v: "L .334 directly beside .839 in the metal ramp; at least one dL > 0.4 pair per metal region"
    basis: target
evidence:
  - look: "pale blade edges right against the dark slate center"
sources: [ref-105]
failure_modes:
  - "A midtone between highlight and dark plane reads as satin."
---
Run the brightest metal steps straight against the darkest plane along streaks and edges; check each metal region for at least one hard light-dark adjacency.
