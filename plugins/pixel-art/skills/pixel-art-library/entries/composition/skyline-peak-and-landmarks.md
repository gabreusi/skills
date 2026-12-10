---
id: composition/skyline-peak-and-landmarks
type: rule
title: Mass a skyline as a triangle with its peak in the middle and 1-3 landmarks
scope:
  kind: [scene]
  view: [front, side]
  material: [building]
  colors: [5, 10]
  size: [80, 180]
  not_for:
    - single sprites
topic: [composition, silhouette]
method: [procedural, parametric-spec]
check: "Column-height maximum in the middle third; at most 3 landmark components."
numbers:
  - v: "peak at 35-60% of width, 1.5-2x the flanks (44 vs 24-29 px)"
    basis: measured
  - v: "1-3 landmarks 20%+ of width apart; fillers 2-10 px"
    basis: measured
evidence:
  - look: "the spire is the peak at mid-width; a coaster arc and a wheel break plain rectangles"
sources: [ref-128]
failure_modes:
  - "Random heights read as a flat strip."
---
Set the height profile first, peaking in the middle third, add 1-3 landmark silhouettes, then fill with plain rectangles.
