---
id: outline/micro-sprite-open-bottom
type: rule
title: On sprites under 12 px, close a 1-px outline everywhere except the bottom row of feet and hems
scope:
  kind: [character]
  view: any
  material: any
  colors: [11, 24]
  size: [6, 13]
  not_for:
    - objects that sit on the ground
topic: [outline, silhouette]
method: [hand-grid]
check: "Fills at least 0.15 L above the outline."
numbers:
  - v: "outline 39-45% of each sprite's px, one color L about 0.2"
    basis: measured
evidence:
  - look: "robe hem in row 9 ends on blue"
sources: [ref-057]
conflicts:
  - "internal-lines-lighter: 16 px and up."
failure_modes:
  - "Doubled diagonal corners eat the interior."
---
Use one dark outline color for every contour and inner separation, drop the corner pixel where two diagonal steps join, and end legs, boots and hems on fill color so the figure stands and gains a row.
