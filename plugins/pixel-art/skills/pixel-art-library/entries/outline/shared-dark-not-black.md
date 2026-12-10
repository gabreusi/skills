---
id: outline/shared-dark-not-black
type: rule
title: Outline every sprite in a set with the palette's shared darkest color, not pure black
scope:
  kind: [character, creature, item, prop]
  view: any
  material: any
  colors: [9, 39]
  size: [16, 105]
  not_for:
    - palettes with no dark below L 0.25
topic: [outline, palette]
method: [hand-grid, parametric-spec]
numbers:
  - v: "outline #181425, L 0.205; shadow-side outline L < 0.25"
    basis: measured
  - v: "wood: #070005, L 0.08, h 330 (shadow hue)"
    basis: measured
evidence:
  - look: "near-black violet contour, lighter green internal borders"
sources: [ref-110, ref-148]
failure_modes:
  - "Pure black on every sprite looks harsh; test no contour px is #000000."
conflicts:
  - "Several 5-17 color pieces (metals, ref-101, run cycles) use #000000."
  - "Low-key 64-200 px figures: #000000 as shadow mass."
---
Take the contour color from the darkest palette entry below L 0.25 and use the same one for every sprite in the set.
