---
id: shading/sclera-shadow-band-by-hue
type: rule
title: Shade the top of an eye's white with a cool pale band as light as the skin, not darker
scope:
  style: [anime]
  element: eye
  kind: [character]
  view: any
  material: any
  colors: [36, 81]
  size: [8, 24]
  not_for:
    - realistic eyes shaded by value
topic: [shading, palette]
method: [hand-grid, parametric-spec]
check: "Band L within 0.03 of the skin; hue 90+ deg away."
numbers:
  - v: "band = top 25-40% of the sclera; L within 0.01 of skin, hue about 110 deg away"
    basis: measured
evidence:
  - look: "pale grey-green band in the 3-4 rows under the lid, as light as the peach skin; white below"
sources: [ref-020]
failure_modes:
  - "A darker grey band dirties the eye."
---
Fill the top quarter to two fifths of the sclera with a cool pale tone at the skin's lightness, rest pure white.
