---
id: palette/foliage-ramp-light-share
type: rule
title: Light a leafy crown with 5 greens drifting teal to yellow, the two lightest on 40-50%
scope:
  kind: [prop, scene]
  view: any
  material: [foliage]
  colors: [8, 18]
  size: [35, 78]
  not_for:
    - pine trees, where the overhead sphere model fails
topic: [palette, ramp]
light: [key-top]
method: [parametric-spec, index-buffer]
numbers:
  - v: "L .33/.43/.57/.74/.84; h 200, 160, 146, 140, 130; base near-black L .2"
    basis: measured
  - v: "two lightest steps on about 45% of the foliage"
    basis: measured
evidence:
  - look: "lime top half, mid and dark greens below, black and blue specks at the base"
sources: [ref-140]
failure_modes:
  - "Too much dark makes the tree heavy and flat."
---
Keep L and hue monotonic, yellowing toward the light; reuse the foliage mid tone as the ground color so the tree sits in the scene.
