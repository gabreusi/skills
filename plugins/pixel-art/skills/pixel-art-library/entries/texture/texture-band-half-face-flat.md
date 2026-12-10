---
id: texture/texture-band-half-face-flat
type: rule
title: Keep at least half of each face flat and gather its texture into one band
scope:
  kind: [prop, tile, item]
  view: any
  material: [stone]
  colors: [8, 16]
  size: [24, 52]
  not_for:
    - round boulders, which need a 3-4 step ramp instead of faces
topic: [texture, detail-density]
method: [hand-grid, parametric-spec]
numbers:
  - v: ">= 50% of each face flat; one texture band per face"
    basis: target
  - v: "shadow face: one 164-px flat block of #384857"
    basis: measured
evidence:
  - look: "flat slate block in the middle; specks and chips in the lower band"
sources: [ref-133]
failure_modes:
  - "Specks spread over the whole face read as noise and flatten the plane."
---
Leave the larger part of every face in its flat base tone; place specks, chips and holes in one band near an edge of the face.
