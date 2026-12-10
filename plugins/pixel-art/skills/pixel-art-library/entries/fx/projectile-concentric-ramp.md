---
id: fx/projectile-concentric-ramp
type: rule
title: "Fill a glowing projectile with 4 concentric bands, darkest on the rim, no outline"
scope:
  kind: [effect, item]
  view: any
  material: [emissive]
  colors: [18, 39]
  size: [6, 50]
  not_for:
    - "thrown props, which need a lit ramp"
topic: [fx, ramp]
light: [emissive]
method: [parametric-spec, hand-grid]
numbers:
  - v: "L about 0.47, 0.71, 0.81, 0.92; hue +25-30 deg per step"
    basis: measured
  - v: "bands 1-2 px; at most 4 colors; core L over ground L by 0.5"
    basis: target
evidence:
  - look: "two 10-14 px balls, green and blue: dark rim band, lighter bands inward"
sources: [ref-071]
failure_modes:
  - "Black outlines or soft gradients dim the glow."
---
Fill the shape rim to center with one 4-step ramp in 1-2 px bands; the rim band is the edge.
