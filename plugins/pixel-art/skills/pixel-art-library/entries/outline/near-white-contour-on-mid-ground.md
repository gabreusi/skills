---
id: outline/near-white-contour-on-mid-ground
type: rule
title: Ring a dark sprite on a mid-value ground with a closed 1-px near-white contour
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [16, 36]
  size: [17, 37]
  not_for:
    - "light or dark grounds, where a dark outline separates"
topic: [outline, readability]
method: [frame-by-frame]
numbers:
  - v: "contour #e6ebe8, L about 0.93; ground mid gray"
    basis: measured
evidence:
  - look: "dark boots and jacket touch a 1-px off-white ring, not the gray ground"
sources: [ref-122]
failure_modes:
  - "A gap in the ring on one frame flickers in motion."
---
Draw the contour around the whole silhouette in one near-white, 4-connected and closed on every frame; separate interior parts by color, not lines.
