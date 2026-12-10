---
id: depth/tone-on-tone-backdrop-motif
type: rule
title: Ring a showcased item with an unlined motif 0.03-0.04 L above a dark field
scope:
  kind: [item, prop]
  view: any
  material: any
  colors: [18, 39]
  size: [102, 229]
  not_for:
    - "scenes with back-plane props: depth/background-props-one-tone-on-dark"
    - light backgrounds
topic: [depth, composition, readability]
light: [low-light]
method: [vector-raster, parametric-spec]
numbers:
  - v: "motif .03-.04 L above an L .20 field, 1 color"
    basis: measured
  - v: "motif ring 1.2-1.8x the subject, box(21,11,170,195)"
    basis: measured
evidence:
  - look: "leaf silhouettes in one slate a hair above near-black, no outline; flask edge at lower right"
sources: [ref-062]
failure_modes:
  - "A motif brighter than .04 L competes with the item."
---
Behind a lone item on a dark field, draw a thematic silhouette in one color just above the field, unlined, ringing the item.
