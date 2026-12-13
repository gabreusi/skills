---
id: perspective/opening-as-narrow-as-its-axis
type: rule
always: true
title: "The end of a tube, cup or ring is an ellipse as narrow as its axis direction makes it"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "front-on styles that show no depth"
topic: [perspective, form]
check: "Flag a wide end ellipse on an axis that runs across the picture."
numbers:
  - v: "short over long side = sine of the angle between axis and picture plane: under 0.25 across the picture, 1 toward the viewer"
    basis: target
evidence:
  - look: "failed: a tube running sideways into a face ends in a wide ellipse, so the end seems aimed out of the screen"
sources: [briefs/2026-12-13-sea-hero-owner-review]
failure_modes:
  - "A sliver under 2 px vanishes: use a straight edge in the rim's shadow colour."
---
Decide where the tube, cup or ring points and draw its end as the ellipse that direction gives, never a default wide one.
