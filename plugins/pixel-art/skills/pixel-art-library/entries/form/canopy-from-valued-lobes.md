---
id: form/canopy-from-valued-lobes
type: rule
title: Build a tree canopy from 3-5 valued lobes filled with leaf tufts
scope:
  kind: [scene, prop]
  view: any
  material: [foliage]
  colors: [16, 45]
  size: [107, 384]
  not_for:
  - canopies under about 16 px, which are one lobe
  - 1-4 color palettes
topic: [form, texture, shading]
light: [key-top-left, key-top]
method: [stamp-cluster, hand-grid]
numbers:
  - v: "3-5 large lobes, each with its own value: light top, dark underside"
    basis: target
  - v: "leaf tufts 3-6 px with a light edge on the sun side and shadow beneath; sky holes only at the outer edge"
    basis: target
evidence:
  - look: "failed canopy: unioned ellipses, no big forms"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap]
failure_modes:
- One mass with random clumps and a rim on every edge has no value structure.
---
Block the canopy as 3-5 lobes, shade each lobe as one form (lit top, dark underside), then texture each lobe with small leaf tufts lit on the sun side.
