---
id: palette/every-colour-through-the-medium
type: rule
always: true
title: "Every thing in a place takes the cast of its medium as much as its neighbours do"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "emissive things; UI and text"
topic: [palette, depth, light]
check: "Flag a thing that kept its clear-air chroma where its neighbours lost theirs."
numbers:
  - v: "shift each thing as far as the subject moved in hue, chroma and value, further with distance; under water red and orange fade first"
    basis: target
evidence:
  - look: "failed: a full-chroma orange tube beside a character rightly dulled by the water: it looks pasted in"
sources: [briefs/2026-12-13-sea-hero-owner-review]
failure_modes:
  - "An equal tint flattens the piece: keep the subject the largest contrast by value."
---
Name the medium (water, fog, dusk, a coloured lamp) and pass every local colour through it: hue toward the medium, chroma and value down with distance.
