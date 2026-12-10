---
id: light/dappled-light-flat-patch
type: rule
title: Paint a sun dapple as one flat light shape with an even 1-px rim, surface lines redrawn inside
scope:
  kind: [scene]
  view: any
  material: any
  colors: [38, 84]
  size: [160, 360]
  not_for:
    - light as gradient or dither
topic: [light, shading]
light: [key-top-left]
method: [vector-raster, hand-grid]
numbers:
  - v: "patch L about 0.89; rim 1 px, L about 0.72"
    basis: measured
evidence:
  - look: "a 50x45 px cream blob with satellite blobs on a teal wall, ringed by an even 1-px yellow-green rim; mortar lines continue inside in pale cream"
sources: [ref-008]
failure_modes:
  - "Gradient patches read as haze, not sun."
---
Lay sunlight last as one flat light color clipped to the surface, ring it with a uniform 1-px mid tone, and redraw the surface's lines inside it a shade darker than the patch.
