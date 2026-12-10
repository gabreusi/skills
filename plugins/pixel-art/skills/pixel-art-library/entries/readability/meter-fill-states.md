---
id: readability/meter-fill-states
type: rule
title: Show a meter's level by value - banded fill, one bright fill-front column, empty in the same hue's dark
scope:
  kind: [ui]
  view: any
  material: any
  colors: [10, 22]
  size: [9, 85]
  not_for:
    - grey empty states
topic: [readability, light]
method: [parametric-spec, procedural]
check: "One bright column per partial bar; empty hue within 15 deg of full."
numbers:
  - v: "3 bands; front 1 px wide with a white top px; empty L 0.27"
    basis: measured
evidence:
  - look: "bar fill in 3 rows (scarlet, crimson, maroon); a 1-px salmon column with a white top pixel at the fill end; dark wine after"
sources: [ref-025]
failure_modes:
  - "Grey empties and no fill front hide the level."
---
Fill the full part in horizontal ramp bands, mark its end with one bright 1-px column, and draw the empty part in the same hue's dark step, unlit.
