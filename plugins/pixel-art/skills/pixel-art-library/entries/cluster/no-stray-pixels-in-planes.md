---
id: cluster/no-stray-pixels-in-planes
type: anti-pattern
title: 'No stray single pixels: fold specks into bands, keep single pixels only by role'
scope:
  kind: [item, prop, character, creature, scene]
  view: any
  material: any
  colors: [11, 45]
  size: [24, 384]
  not_for:
  - star fields, sparks, small-cluster motifs
topic: [cluster, readability]
method: [index-buffer, hand-grid]
check: Flag pixels with no same-color neighbour, 0.15 L off their plane.
numbers:
  - v: "orphans 17.44 to 3.57 per 1000 fg px after merging clusters under 3 px"
    basis: measured
  - v: "test: lone bubble pixels read as dirt"
    basis: measured
evidence:
  - look: "broad shading bands, a single 2x2 coin"
  - look: "lone 1-px bubbles read as noise"
sources: [ref-087, briefs/the-listener-under-the-ice]
failure_modes:
- A blind merge erases eyes and gems.
---
After shading, fold specks into the neighbour band; a lone pixel needs a role (eye, gem, specular, light core, slope AA, sparks, blade/strand tips).
