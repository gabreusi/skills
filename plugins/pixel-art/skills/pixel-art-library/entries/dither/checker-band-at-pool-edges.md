---
id: dither/checker-band-at-pool-edges
type: rule
title: Dither a light pool, disc or glow strip only in narrow checker bands at step edges
scope:
  kind: [scene]
  view: any
  material: any
  colors: [6, 163]
  size: [147, 576]
  not_for:
    - material texture; whole-canvas gradients
topic: [dither, light]
light: [night, emissive, low-light]
method: [procedural, vector-raster]
numbers:
  - v: "checker band 2-4 px, then a 1-2 px 25% fringe"
    basis: target
  - v: "discs r 3-8 px, 1-3 px checker per edge"
    basis: measured
  - v: "strip: 6-8 steps, 1-2 checker rows per seam"
    basis: measured
evidence:
  - look: "a 4-px checker band where the blue pool meets the dark"
  - look: "discs with 1-3 px checker edges"
sources: [ref-007, ref-038, ref-005]
failure_modes:
  - "Checker between non-adjacent steps or over flats reads as grain."
---
Fill pools flat; checker only two neighbour steps of one ramp in a band a few px wide at each edge.
