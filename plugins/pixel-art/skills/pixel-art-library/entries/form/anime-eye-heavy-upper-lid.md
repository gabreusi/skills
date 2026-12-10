---
id: form/anime-eye-heavy-upper-lid
type: rule
title: Draw a small anime eye with a heavy tapered upper lid, no lower lid line and one AA pixel per lash end
scope:
  style: [anime]
  element: eye
  kind: [character]
  view: any
  material: any
  colors: [8, 60]
  size: [8, 24]
  not_for:
    - bust-scale eyes (detail-density/bust-eye-lash-wedge)
topic: [form, outline, detail-density]
method: [hand-grid, parametric-spec]
check: "No dark px below the sclera's lowest white row."
numbers:
  - v: "lid L .27: 1 px at the inner end, 2-3 px over iris and outer corner"
    basis: measured
  - v: "one mauve px (L .44) per lash end; no other AA"
    basis: measured
evidence:
  - look: "20-px eye: lid 1 px inside, 2-3 px over the iris; no lower line; mauve px at lash tips"
sources: [ref-020]
failure_modes:
  - "A lined lower lid reads as a cartoon ring."
---
Draw the upper lid first as the darkest line, thickening outward; leave the lower lid unlined so white meets skin.
