---
id: detail-density/clumps-on-light-dark-border
type: rule
title: Put leaf clumps only in the crown's light/dark border band
scope:
  kind: [prop, scene]
  view: any
  material: [foliage]
  colors: [8, 18]
  size: [35, 78]
  not_for:
    - 16 px trees (1-2 clumps a side)
topic: [detail-density, texture]
light: [key-top]
method: [parametric-spec, stamp-cluster]
numbers:
  - v: "edge clumps 2-7 px with a pointed tip; cap at most 1 mark per 50 px"
    basis: measured
  - v: "clump density higher in the bottom third than the top half"
    basis: guard
evidence:
  - look: "rows 22-44: light and mid clumps bite into the dark base"
sources: [ref-140]
failure_modes:
  - "Clumps everywhere read as speckle."
---
Light the mass as one overhead sphere in flat zones, then break only the boundary between lit and dark into leaf clumps both ways.
