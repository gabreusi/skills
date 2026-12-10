---
id: light/chromatic-banded-cast-shadow
type: rule
title: On a pale ground, cast a large object's shadow in violet-to-cyan bands parallel to its edge
scope:
  kind: [item, prop]
  view: any
  material: any
  colors: [35, 78]
  size: [115, 258]
  not_for:
    - small items (light/cast-shadow-darkest-at-contact)
topic: [light, palette]
light: [key-top-right]
method: [vector-raster, hand-grid]
numbers:
  - v: "violet core L .5-.62, body .68-.73, pale blue .82, cyan rim .93"
    basis: measured
  - v: "bands 1-4 px, parallel to the edge"
    basis: measured
evidence:
  - look: "shadow on cream ground: violet core, lavender, pale blue, then 1-3 px cyan rim bands following the edge, flicked tails"
sources: [ref-055]
failure_modes:
  - "A grey shadow copied from the photo deadens the piece."
---
Band the shadow from a violet core out to a thin cyan rim, no outline; keep the rim below the focal highlight.
