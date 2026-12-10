---
id: texture/specks-in-transparent-body
type: rule
title: Fleck a gem or liquid with 1-2 px off-step specks on about 5% of its area
scope:
  kind: [item, prop]
  view: any
  material: [gem, liquid, glass]
  colors: [5, 22]
  size: [21, 48]
  not_for:
    - 12 px icons; opaque matte materials
topic: [texture, cluster, light]
method: [hand-grid, procedural]
numbers:
  - v: "gem specks about 5% of area; under 10 orphans/1000 px"
    basis: measured
  - v: "bubbles about 5 per 100 liquid px"
    basis: measured
evidence:
  - look: "indigo specks sit mostly in the gem's shadow facets"
  - look: "bubble pixels, none on the outline"
sources: [ref-090, ref-114]
failure_modes:
  - "Specks touching the outline or above the cap read as noise."
---
Scatter 1-2 px specks inside: in a gem an adjacent off-ramp hue, mostly in shadow facets; in liquid, bubbles in the next lighter and darker steps. Keep them off the outline band.
