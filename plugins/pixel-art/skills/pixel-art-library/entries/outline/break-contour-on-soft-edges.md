---
id: outline/break-contour-on-soft-edges
type: rule
title: Leave soft edges as broken lines or gaps and let closure finish them
scope:
  kind: [character, creature]
  view: any
  material: [skin, fur, hair]
  colors: [2, 40]
  size: [29, 64]
  not_for:
    - hard surfaces; edges on a same-value ground
topic: [outline, line, readability]
method: [hand-grid]
numbers:
  - v: "lower lid: two 3-4 px dashes"
    basis: measured
  - v: "at least one gap per soft form"
    basis: target
evidence:
  - look: "cheek and snout contours are left open; hair is a solid mass"
  - look: "the lower eyelid is two short dashes instead of a line"
sources: [ref-065, ref-097]
failure_modes:
  - "Closed contours everywhere look like a coloring book."
---
On soft forms (cheek, snout, lower lid, crease), stop the line on the lit side or draw it as 1-px runs with 1-2 px gaps; keep closed contours for hard edges.
