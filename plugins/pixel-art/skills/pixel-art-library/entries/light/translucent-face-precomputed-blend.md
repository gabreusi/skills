---
id: light/translucent-face-precomputed-blend
type: rule
title: Fill a translucent face with fixed mixes of its edge color over what lies behind it
scope:
  kind: [prop, item, effect]
  view: any
  material: [glass, emissive]
  colors: [24, 54]
  size: [34, 75]
  not_for:
    - glass meant to hide its background
topic: [light, palette]
method: [parametric-spec, vector-raster]
numbers:
  - v: "about 30% line color over the ground, 50% over the shadow"
    basis: measured
evidence:
  - look: "50-px 2:1 wire cube of bright green lines; faces grey-green over the slate ground, darker green over the grey shadow ellipse"
sources: [ref-019]
failure_modes:
  - "One flat face color reads as solid."
---
Give each translucent face precomputed mixes of its line color, about a third over the ground and half over the shadow, then snap them into the palette.
