---
id: texture/texture-last-on-large-faces
type: rule
title: Add brick or grain texture last, only on large faces, stopping at every face edge
scope:
  kind: [prop, tile]
  view: any
  material: [stone, wood]
  colors: [9, 21]
  size: [19, 105]
  not_for:
    - glance-size sprites, where texture does not read
topic: [texture, detail-density]
method: [hand-grid, parametric-spec]
numbers:
  - v: "texture clusters 2-3 px; median cluster 2, 23% singletons"
    basis: measured
evidence:
  - look: "bricks on the arch front; grain marks on the barrel's lit wood band"
  - look: "grain dashes on lit top faces only"
sources: [ref-101, ref-148]
failure_modes:
  - "Texture crossing a face boundary flattens the planes."
---
Finish form and face tones first; then add bricks or grain as 1-3 px clusters from the face's own ramp on the largest lit faces, along the grain, leaving narrow and shadow faces plain.
