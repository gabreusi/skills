---
id: palette/variant-set-shared-ramps
type: rule
title: Draw every variant of an item or icon set from one locked set of material ramps
scope:
  kind: [item, prop, icon, ui]
  view: any
  material: any
  colors: [24, 81]
  size: [9, 75]
  not_for:
    - a variant meant to look alien
topic: [palette, ramp]
method: [index-buffer, parametric-spec]
check: "Each item's colors are a subset of the locked palette."
numbers:
  - v: "4 ramps of 4-5 steps shared by 3 of 4 props"
    basis: measured
  - v: "one warm ramp serves 7 icons"
    basis: measured
  - v: "6-color eye skeleton fixed; swap a 3-4 step iris row"
    basis: measured
evidence:
  - look: "50-px disc reuses the globes' sea, land and cloud hexes"
sources: [ref-019, ref-028, ref-020]
failure_modes:
  - "Per-variant palettes drift into near-duplicate hexes."
---
Define the material ramps once, lock them, and build every variant from them; make variants by swapping one ramp row.
