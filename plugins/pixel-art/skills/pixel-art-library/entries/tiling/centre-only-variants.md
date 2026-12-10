---
id: tiling/centre-only-variants
type: rule
title: Make tile variants by repainting only the centre inside a fixed 3-px ring
scope:
  kind: [tile]
  view: any
  material: any
  colors: [8, 16]
  size: [16, 32]
  not_for:
    - brick or coursed fills, whose rows must stay aligned across the ring
topic: [tiling, detail-density]
method: [tile-assembly, procedural]
check: "Ring px of every variant equal the master."
numbers:
  - v: "ring about 3 px; 4-8 variants for fill and top tiles"
    basis: target
evidence:
  - look: "copies with blanked centres and the border ring kept"
sources: [ref-104]
failure_modes:
  - "One fill tile repeated over a large area shows the grid."
---
Copy the master, blank its interior inside a ring of about 3 px, and repaint the centre with the same ramp and cluster style; place the variants at random.
