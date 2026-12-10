---
id: light/bevel-line-on-top-edges
type: rule
title: Mark a block's or facet's lit edges with a 1-px bright line
scope:
  kind: [prop, tile]
  view: [isometric, three-quarter, front]
  material: any
  colors: [10, 49]
  size: [19, 91]
  not_for:
    - round canopies and curved props
topic: [light, outline, form]
method: [parametric-spec, hand-grid]
numbers:
  - v: "outer contour black on at least 60% of its px; no black inside the silhouette"
    basis: target
evidence:
  - look: "yellow lines on top-face edges and the front corner; black outside"
  - look: "peach lines on lit facet edges"
sources: [ref-101, ref-091, ref-078]
failure_modes:
  - "Black lines between faces turn the block into a diagram."
---
Separate faces by tone alone and run a 1-px line, 1-2 steps above the brighter face, along convex edges between lit faces (on a block: top edges and near corner).
