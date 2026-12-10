---
id: shading/two-tone-cloud-sky-shadow
type: rule
title: Paint a daylight cloud in two tones and reuse its shadow tone as the lowest sky band
scope:
  kind: [scene]
  view: any
  material: [cloud, sky]
  colors: [16, 36]
  size: [304, 682]
  not_for:
    - "dusk clouds shaded by hue: shading/cloud-by-hue"
topic: [shading, palette]
light: [key-top-left]
method: [parametric-spec, vector-raster]
numbers:
  - v: "light #c6f8f9 L .94 low chroma; shadow #7dd2f7 L .82 = horizon sky band"
    basis: measured
  - v: "only these 2 colors inside the cloud boxes"
    basis: measured
evidence:
  - look: "near-white masses, one light-blue shadow tone on the lower and trailing side, no outline"
sources: [ref-064]
failure_modes:
  - "A third darker cloud tone turns a fair-weather sky stormy."
---
Fill clouds with one near-white and one shadow step wrapping the bottom and trailing side; make that shadow the sky band nearest the horizon.
