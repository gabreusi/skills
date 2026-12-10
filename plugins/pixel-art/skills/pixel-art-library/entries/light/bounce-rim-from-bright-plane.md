---
id: light/bounce-rim-from-bright-plane
type: rule
title: Rim the sides facing the brightest plane with 1 px or a small crescent of that plane's color
scope:
  kind: [character, prop]
  view: any
  material: any
  colors: [16, 36]
  size: [56, 124]
  not_for:
    - "scenes with no large bright plane"
topic: [light, shading]
light: [uplight, diffuse]
method: [vector-raster, parametric-spec]
numbers:
  - v: "1-px line or 2-3 px crescent; no other shading"
    basis: measured
evidence:
  - look: "rows 108-124: pale cyan crescent under the chin and along the lower bang edge, flat skin elsewhere"
sources: [ref-006]
failure_modes:
  - "Rims on every side lose the source."
---
Add the bright plane's own color (water, floor, screen) as a 1-px line or short crescent on each object's side facing it: chin, bang edge, can side; keep the rest flat.
