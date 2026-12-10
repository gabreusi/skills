---
id: readability/segmented-meter-cells
type: rule
title: Split a segmented meter into 3-px cells with 1-px dividers and one highlight dot per lit cell
scope:
  kind: [ui]
  view: any
  material: any
  colors: [10, 22]
  size: [9, 85]
  not_for:
    - continuous meters (readability/meter-fill-states)
topic: [readability, detail-density]
method: [procedural, hand-grid]
numbers:
  - v: "cells 3 px wide; dividers 1 px in the dark-wine step; 1 white px per lit cell"
    basis: measured
evidence:
  - look: "30-px bar: red cells 3 px wide between 1-px dark dividers, a white dot at the top right of each; the last cells dark wine"
sources: [ref-025]
failure_modes:
  - "Wide cells without dividers read as one bar."
---
Cut the fill into 3-px cells with 1-px dark dividers, put one white dot in each lit cell, and draw empty cells unlit.
