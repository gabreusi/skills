---
id: texture/edge-only-scratches
type: rule
title: Scratch metal only on its bright edges, as 1-2 px notches of the mid step
scope:
  kind: [item, prop, character]
  view: any
  material: [metal]
  colors: [8, 14]
  size: [16, 64]
  not_for:
    - dark planes, where scratches vanish
topic: [texture, detail-density]
method: [hand-grid]
numbers:
  - v: "15-25% of bright-edge px replaced by the mid step"
    basis: measured
evidence:
  - look: "blade edges notched with mid-grey; center untouched"
sources: [ref-105]
failure_modes:
  - "Scratches across whole planes read as noise."
---
Cut short notches of the middle ramp step into the highlight line where the edge is brightest, and leave the dark planes untouched.
