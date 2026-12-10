---
id: form/tiny-house-two-planes
type: rule
title: Draw a distant house as a lit wall, a shaded wall and a roof pair, unlined, with 1-2 px windows
scope:
  kind: [scene]
  view: [side]
  material: [building]
  colors: [43, 96]
  size: [6, 22]
  not_for:
    - near buildings that need texture and trim
topic: [form, detail-density]
light: [key-top-right]
method: [hand-grid, parametric-spec]
numbers:
  - v: "walls L .90 lit / .74 shaded, hue within 5 deg; roof .57 / .35-.39"
    basis: measured
  - v: "a house 6-8 colors in about 10x10 px"
    basis: measured
evidence:
  - look: "houses 6-12 px wide: cream lit face, tan shaded face, red or dark brown roof, 1x2 and 2x2 blue windows, no outline"
sources: [ref-058]
failure_modes:
  - "Outlined far houses compete with the figure."
---
Split each far house into a lit and a shaded wall plane of one hue and a two-tone roof, add 1-2 px windows, and draw no line.
