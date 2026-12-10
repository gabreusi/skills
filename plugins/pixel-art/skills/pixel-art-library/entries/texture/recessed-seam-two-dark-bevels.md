---
id: texture/recessed-seam-two-dark-bevels
type: rule
title: On a top-down surface, cut a seam as a 1-px line between two darker, notched bevels
scope:
  kind: [tile, prop, scene]
  view: [top-down]
  material: [wood]
  colors: [12, 25]
  size: [67, 150]
  not_for:
    - "side-view planks: texture/plank-grooves-staggered"
    - "1-px cracks in stone or metal: form/groove-with-lit-lip"
topic: [texture, form]
light: [key-top-left]
method: [vector-raster, procedural]
numbers:
  - v: "line L .38; light-side bevel 2-4 px at -.35 L; far bevel 2-3 px at -.2 L"
    basis: measured
  - v: "1-px notches every 2-4 px on both outer edges"
    basis: measured
evidence:
  - look: "1:1 plum line; brown band above-left, tan below-right, both notched"
sources: [ref-015]
failure_modes:
  - "Dark bevel on the far side reads as a ridge."
---
Put the darker bevel on the seam's light-facing side, the lighter on the far side, both below ground value and notched.
