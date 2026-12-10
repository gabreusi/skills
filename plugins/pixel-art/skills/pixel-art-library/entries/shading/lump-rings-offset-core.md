---
id: shading/lump-rings-offset-core
type: rule
title: Model muscle bulk as lumps of three rings with the light core pushed toward the light
scope:
  kind: [creature, character]
  view: any
  material: [skin]
  colors: [8, 18]
  size: [64, 144]
  not_for:
    - hard surfaces (armor, buildings), which need planar bands
topic: [shading, form]
light: [key-top-left]
method: [vector-raster, parametric-spec]
check: "Light-core centroid sits >= 25% of the lump radius toward the light."
numbers:
  - v: "lumps 6-14 px across; core offset 25-35% of the radius"
    basis: target
  - v: "shoulder lump 14x12 px, 3 rings"
    basis: measured
evidence:
  - look: "nested rings on each lump, their light cores offset up and left"
sources: [ref-041]
failure_modes:
  - "Centred cores give pillow shading."
---
Split the body into overlapping lumps where muscles bulge; ring each with dark, mid and a light core offset toward the light, and add a top step only on the 3-4 largest.
