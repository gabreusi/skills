---
id: process/carve-from-bounding-cuboid
type: rule
title: Build isometric props from a wire bounding box, carve it, then fill faces by normal
scope:
  kind: [prop, tile]
  view: [isometric]
  material: any
  colors: [10, 21]
  size: [19, 87]
  not_for:
    - organic or round subjects (carving makes them stiff)
topic: [process, form]
method: [parametric-spec, 3d-prerender]
numbers:
  - v: "7 stages: grid, wire box, carve, face flats, rim lines, texture, 1-px sparks"
    basis: measured
evidence:
  - look: "wireframes with carved openings; rose guide on a new face"
sources: [ref-101]
failure_modes:
  - "Faces painted before carving keep the wrong tone where an opening exposes a new normal."
---
Start from the bounding box wireframe, subtract boxes and prisms for openings and steps, then fill each resulting face with its normal's tone before rims and texture.
