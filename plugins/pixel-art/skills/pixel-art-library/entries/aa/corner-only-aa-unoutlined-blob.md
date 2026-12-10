---
id: aa/corner-only-aa-unoutlined-blob
type: rule
title: Round an unoutlined blob with one AA pixel per concave corner, none on its diagonals
scope:
  kind: [creature, character, item]
  view: any
  material: any
  colors: [4, 9]
  size: [14, 30]
  not_for:
    - outlined sprites (aa/inner-step-pixel)
    - sprites crossing changing backgrounds
topic: [aa, silhouette]
method: [hand-grid, frame-by-frame]
numbers:
  - v: "6 AA px: (7,7), (4,11), (4,15) and mirrors"
    basis: measured
  - v: "AA L 0.677 between fill 0.820 and field 0.459"
    basis: measured
evidence:
  - look: "peach flank on brown: 1:1 steps rows 7-10, 4-px flat rows 11-15, a mid-brown pixel at each flat end"
sources: [ref-010]
conflicts:
  - "outlined sprites: AA goes inside the step (aa/inner-step-pixel)"
failure_modes:
  - "AA on every diagonal blurs; stale AA left where the shape moved."
---
Build the curve from 1:1 diagonals and 3-4 px flats; put one fill-to-field midpoint pixel where a diagonal meets a flat, and redo it each frame.
