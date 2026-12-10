---
id: light/spill-flat-bands-crossed-by-structure
type: rule
title: Paint an emitter's spill as 2-4 flat bands and draw the wall's structure across their edges
scope:
  kind: [scene]
  view: any
  material: [emissive, building]
  colors: [34, 103]
  size: [51, 114]
  not_for:
    - "sprites near 32 px"
topic: [light, shading]
light: [emissive, night]
method: [parametric-spec, vector-raster]
numbers:
  - v: "bands 10-12 px, L up .12-.18 toward the source"
    basis: measured
  - v: "at most 4 colors per spill region, bands 8+ px wide"
    basis: guard
  - v: "glow round a light box: 2-3 bands, L down about .06 each"
    basis: measured
evidence:
  - look: "plum to orange in 4 bands, slats drawn over the seams"
  - look: "flat blue bands stepping out from the light box"
sources: [ref-050, ref-059]
failure_modes:
  - "A smooth gradient glow blurs the pixel look and adds colors."
---
Quantize the spill by distance into a few wide flat bands, then let slats, rails and windows cut across the seams.
