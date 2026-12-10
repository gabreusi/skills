---
id: shading/cloud-shadow-far-side-varied
type: rule
title: Keep each cloud lobe's shadow on its far side and give no two lobes the same shadow
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [80, 180]
  size: [57, 129]
  not_for:
    - "small flat clouds of 2-4 bumps"
topic: [shading, light]
light: [key-top-left, key-top-right]
method: [procedural, index-buffer]
numbers:
  - v: "arc 40-70 degrees either side of the far point, thinning to nothing at both ends; 5 of 16 lobes unshaded"
    basis: target
evidence:
  - look: "failed: arcs round the upper-left edge of the front lobes put shadow on their lit tops"
sources: [briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "One crescent recipe on every lobe reads as artificial."
---
Shade a lobe only on its side away from the light. Vary the shadows: one runs on along the edge of the lobe in front so the two join, others stop short, some lobes have none.
