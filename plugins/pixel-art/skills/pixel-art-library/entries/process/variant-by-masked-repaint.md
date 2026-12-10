---
id: process/variant-by-masked-repaint
type: rule
title: Make a character variant by duplicating it and repainting only a declared mask
scope:
  kind: [character]
  view: any
  material: any
  colors: [19, 42]
  size: [105, 235]
  not_for:
    - pose or proportion changes
topic: [process]
method: [index-buffer, hand-grid]
check: "Pixel diff of variant against base is empty outside the mask."
numbers:
  - v: "hair variant: changes only in rows 10-69; the rest identical at dx=150"
    basis: measured
evidence:
  - look: "curls version; body and face match the ponytail version pixel for pixel"
sources: [ref-002]
failure_modes:
  - "Redrawing the whole figure drifts the body between variants."
---
Copy the base figure, declare the region that changes (hair, plus what it now covers), repaint only inside it, and diff against the base.
