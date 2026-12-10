---
id: outline/ground-halo-low-contrast-edge
type: rule
title: Put a 1-px pale halo only where an unlined figure nearly matches the ground's value
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 16]
  size: [44, 99]
  not_for:
    - "closed rings: outline/near-white-contour-on-mid-ground"
topic: [outline, readability]
method: [hand-grid]
numbers:
  - v: "halo 0.15+ L above a wall within 0.1 L of the edge"
    basis: measured
evidence:
  - look: "pale 1-px rim between plum head and gray-blue wall; none on the pale floor"
sources: [ref-073]
failure_modes:
  - "A halo on every edge reads as a sticker."
---
Where the figure's edge is within 0.1 L of the ground, add 1 px of a lighter ground tone outside it; skip edges 0.3 L apart.
