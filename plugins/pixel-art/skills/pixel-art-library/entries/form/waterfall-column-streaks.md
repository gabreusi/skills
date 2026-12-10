---
id: form/waterfall-column-streaks
type: rule
title: Paint a still waterfall as vertical pale-grey streaks, brightest at the center, between dark rock
scope:
  kind: [scene]
  view: any
  material: [water]
  colors: [27, 60]
  size: [47, 105]
  not_for:
    - "animated falls (fx/waterfall-streaks-translate)"
topic: [form, texture]
light: [diffuse]
method: [paint-downscale, procedural]
numbers:
  - v: "3-5 greys L .70-.99; rock beside it L < .40"
    basis: measured
  - v: "1-px white sparkles, 1-3 per 100 px"
    basis: measured
evidence:
  - look: "40-px column: blue-grey streaks at the sides, near-white core widening downward, dark teal rock both sides"
sources: [ref-063]
failure_modes:
  - "A flat white column with no streaks reads as a wall."
---
Run long vertical streaks of a few pale greys, lightest down the middle; frame the fall with dark rock; add rare 1-px sparkles.
