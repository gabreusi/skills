---
id: form/dark-side-contour-lines
type: rule
title: Suggest detail on an unlit side with 1-px contour lines, never filled shading
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [19, 42]
  size: [127, 285]
  not_for:
    - lit surfaces; small objects
topic: [form, light]
light: [backlight, night]
method: [hand-grid, stroke-organic]
numbers:
  - v: "lines in 2-3 colors 0.08-0.18 L above the dark base; no fills"
    basis: measured
evidence:
  - look: "40-px storm spiral of nested 1-px blue lines in 2-3 tones on a flat near-black violet ground"
sources: [ref-045]
failure_modes:
  - "Fills on the dark side lift it and lose the backlit read."
---
Keep the unlit side flat and draw its structure as nested 1-px curves slightly above the base value, spirals for storms; no fills.
