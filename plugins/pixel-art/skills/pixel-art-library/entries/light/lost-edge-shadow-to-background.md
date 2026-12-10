---
id: light/lost-edge-shadow-to-background
type: rule
title: On a dark ground, paint the unlit side in the background color itself
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  colors: [8, 18]
  size: [33, 73]
  not_for:
    - "gameplay sprites near 24 px (keep 60% lit)"
topic: [light, shading, readability]
light: [low-light, key-side, rim]
method: [parametric-spec, 3d-prerender]
numbers:
  - v: "about half the head is ground color"
    basis: measured
  - v: "ground 40-55% of the hull; key or rim on 30%+ of the perimeter"
    basis: guard
  - v: "rim 2 steps, 1-4 px dashes (runs <= 6), 15% of head px"
    basis: measured
evidence:
  - look: "left half 2-4 browns; right half ground color, blue rim dashes"
sources: [ref-080]
failure_modes:
  - "A shadow tone instead of the ground keeps the edge."
---
Set unlit pixels to the ground color; let catchlights and a broken opposite-hue rim carry the lost side.
