---
id: light/light-cone-silhouettes
type: rule
title: Draw a light cone as a flat wedge with a lighter core, ray stripes and sparse dust; objects inside go dark
scope:
  kind: [scene, effect]
  view: any
  material: [emissive]
  colors: [8, 18]
  size: [47, 105]
  not_for:
    - translucent shafts over detail (light/constant-lift-shaft-overlay)
topic: [light, fx]
light: [key-top]
method: [parametric-spec, procedural]
numbers:
  - v: "core about +0.04 L over the edge band"
    basis: measured
  - v: "dust 1-2% of cone px, lightest step, inside only"
    basis: target
evidence:
  - look: "orange wedge, ray stripes, dark figure"
sources: [ref-099]
failure_modes:
  - "Uniform dust reads as noise."
---
Fill the cone flat with a slightly lighter core, add separate 1-px parallel ray stripes, then a few dust pixels; turn objects inside into near-black silhouettes edged in the cone's darker step.
