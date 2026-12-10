---
id: proportion/figure-head-count
type: rule
title: Check a figure's proportions by head count before detailing
scope:
  kind: [character]
  view: any
  material: any
  colors: [8, 45]
  size: [40, 105]
  not_for:
  - chibi and super-deformed figures (2-3 heads)
  - figures under about 30 px
topic: [proportion]
method: [hand-grid]
numbers:
  - v: "a realistic figure of about 70 px is 6.5-7 heads; legs about half the height"
    basis: target
  - v: "submerged parts look about 0.75 as deep (refraction)"
    basis: target
evidence:
  - look: "legs below the water line longer than the torso"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap]
failure_modes:
- Legs drawn to fill the space (a polygon down to a fixed row) come out too long.
---
Mark the head height and count heads before shading: legs about half of the figure, torso and head the other half; compress anything seen through water to about 0.75 of its depth.
