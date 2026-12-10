---
id: light/reflection-flip-darken-shift
type: rule
title: Reflect a skyline by flipping it, darkening it and shifting random rows 1 px
scope:
  kind: [scene]
  view: [front, side, perspective]
  material: [water, building]
  colors: [34, 154]
  size: [40, 507]
  not_for:
    - rough or choppy water
topic: [light, fx, depth]
method: [procedural, parametric-spec]
numbers:
  - v: "greys -0.15 to -0.24 L, accent C -25%"
    basis: measured
  - v: "puddle: 2-8 px clusters, 1-3 px gaps"
    basis: measured
  - v: "lake: -0.1 L, chroma up slightly"
    basis: measured
evidence:
  - look: "towers flipped below the waterline in darker greys (L 0.29 to 0.45)"
  - look: "the sign reflected as tan clumps with dark teal gaps between them"
sources: [ref-128, ref-050, ref-023]
conflicts:
  - "daylit lake: chroma up"
failure_modes:
  - "A full-value mirror reads as a second city."
---
Flip the scene below the waterline, move it a step toward the water's value, drain chroma, then shift or break rows.
