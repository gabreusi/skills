---
id: form/no-cloned-wedge-blades
type: anti-pattern
title: Draw grass blades and hair locks as varied 1-px strokes, not cloned wedges
scope:
  kind: [tile, scene, prop, character, creature]
  view: any
  material: [grass, foliage, hair, fur]
  colors: [5, 40]
  size: [14, 192]
  not_for:
    - "chunky styles with 2-3 px clump tufts"
topic: [form, line, cluster]
method: [hand-grid, index-buffer, vector-raster, stroke-organic]
check: Flag 3+ protrusions on one edge with the same row-width profile.
numbers:
  - v: "tests: 5/5 tufts and 10/10 bangs one wedge; drawn grass: 1-px blades 3-5 px"
    basis: measured
evidence:
  - look: "every tuft the same stair wedge"
  - look: "right way: uneven 1-px blades"
sources: [briefs/2026-12-08-ascii-examples-ab2, ref-093]
failure_modes:
  - "One height profile or shape function per tuft or lock repeats one triangle."
---
Draw each blade or lock as its own 1-px stroke (lit tip, darker root), varying length, lean and curve; fill only the mass behind.
