---
id: palette/two-branch-hue-ramp
type: rule
title: Split a material's ramp into a warm light branch and a cool shadow branch
scope:
  kind: [item, prop, creature]
  view: any
  material: any
  colors: [8, 18]
  size: [8, 60]
  not_for:
    - faceted forms (swords, ingots)
    - canopies over 24 px
topic: [palette, ramp]
light: [key-top-left, key-top-right]
method: [hand-grid, parametric-spec]
numbers:
  - v: "lights +6/+12/+28 deg to yellow; shadows -35 to -45 deg to magenta"
    basis: measured
  - v: "4 steps, +0.07-0.09 L each, 36-128 deg turn in all"
    basis: measured
  - v: "skin +57, apple +65 deg shadow to light; 4-5 steps 0.1-0.15 L apart"
    basis: measured
evidence:
  - look: "orange left third; crimson-magenta at right"
sources: [ref-004, ref-125, ref-099]
failure_modes:
  - "Steps under 0.03 L read as hue only; skin past 40 deg looks sick."
---
Ramp the base color in two branches: lighter steps rotate toward yellow, darker toward magenta or the scene's shadow hue; keep neighbour steps at least 0.06 L apart.
