---
id: light/dappled-recolor-repeated-members
type: rule
title: Light a run of a repeated object by swapping whole members from a cool shade pair to a warm light pair
scope:
  kind: [scene]
  view: any
  material: any
  colors: [43, 96]
  size: [171, 384]
  not_for:
    - scenes with nothing overhead to cast the gaps
topic: [light, palette]
light: [key-top-right]
method: [hand-grid, index-buffer]
numbers:
  - v: "shade pair L .66-.77, h 230-258; light pair L .90-.94, h 56-70"
    basis: measured
evidence:
  - look: "picket fence: 5 middle pickets peach, outer ones blue-grey, same 7-px picket shape, aligned under gaps in the canopy"
sources: [ref-058]
failure_modes:
  - "A gradient across the run reads as fog, not dappled sun."
---
Draw the repeated members in their cool shade pair, then recolor a contiguous run of them to a warm light pair where the canopy opens; keep the shapes identical.
