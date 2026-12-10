---
id: fx/caustic-blob-drift
type: rule
title: Animate caustics as two-color blobs that drift and reshape every frame
scope:
  kind: [scene, tile, effect]
  view: any
  material: [water]
  motion: [loop]
  colors: [30, 65]
  size: [158, 354]
  not_for:
    - single-pixel sparkle, which reads as noise
topic: [fx, texture]
method: [procedural, palette-animation]
numbers:
  - v: "blobs 6-30 px wide on 5-10% of the water, #56acc4 plus near-white"
    basis: measured
  - v: "2.3-11.5% of px change per frame; no repeat in 8.4 s"
    basis: measured
evidence:
  - look: "light-blue blobs with white cores over the teal tint"
sources: [ref-029]
failure_modes:
  - "Static caustics make water read as floor."
---
Overlay irregular, horizontally stretched blobs of a light water color with near-white cores, moving and reshaping them a little each frame.
