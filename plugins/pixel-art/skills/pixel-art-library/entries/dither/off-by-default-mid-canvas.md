---
id: dither/off-by-default-mid-canvas
type: rule
title: Dither off by default at 120-200 px, 20+ colors
scope:
  kind: [scene]
  view: any
  material: any
  colors: [20, 64]
  size: [120, 200]
  not_for:
  - 2-8 color palettes (dither makes the tone there)
  - retro dither styles
topic: [dither, texture]
method: [index-buffer]
numbers:
  - v: "checker share under 2%"
    caveat: "foreground share; on full-bleed scenes count all pixels"
    basis: target
  - v: "dither only in transitions 1-2 rows tall"
    basis: target
evidence:
  - look: "sky bands with dithered seams between"
  - look: "right way: two flat blue bands"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap, ref-026]
failure_modes:
- Global ordered dither turns gradients to noise.
conflicts:
- "ref-014 (270 px): dither/checker-only-at-seams"
---
Leave dither off; separate tones by flat bands with ragged seams, dithering only where a gradient would visibly band.
