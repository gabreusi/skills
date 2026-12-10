---
id: form/foam-core-and-rim
type: rule
title: Draw foam as scalloped white shapes with a 1-px pale cyan rim, not as specks
scope:
  kind: any
  view: any
  material: [water]
  colors: [14, 30]
  size: [30, 66]
  not_for:
    - opaque materials
topic: [form, cluster]
method: [hand-grid, parametric-spec]
numbers:
  - v: "core L 1.0; rim L .83-.89, cyan hue, 1 px; bumps 2-3 px"
    basis: measured
  - v: "spray: 1-3 blobs of 3-8 px past the crest"
    basis: measured
  - v: "orphans under 120 per 1000 fg px (piece: 170, speckled)"
    basis: target
evidence:
  - look: "white foam, pale rims; droplet at x 47-50, y 22-25"
sources: [ref-144]
failure_modes:
  - "Per-pixel foam reads as noise."
---
Shape foam as white clusters with scalloped edges and a 1-px pale cyan rim where they meet water; throw spray as a few small blobs along the motion.
