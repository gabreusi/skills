---
id: outline/open-at-ground-contact
type: rule
title: Open a sitting creature's outline where its feet touch the cast shadow
scope:
  kind: [creature, character]
  view: any
  material: any
  colors: [10, 21]
  size: [30, 67]
  not_for:
    - "flying or floating sprites"
topic: [outline, light]
method: [hand-grid, parametric-spec]
check: "No outline pixel between a foot pixel and the shadow strip."
numbers:
  - v: "black gaps at x 33-41 and 48-56 on rows 57-58"
    basis: measured
  - v: "shadow = ground hue, L -.08"
    basis: measured
evidence:
  - look: "1-px black around the legs stops at the bottom rows; feet sit on the pale lilac shadow"
sources: [ref-060]
failure_modes:
  - "A closed outline under the feet makes the sprite float."
---
Run the 1-px outline round the body but leave the feet's bottom rows on their fill so they meet the shadow directly.
