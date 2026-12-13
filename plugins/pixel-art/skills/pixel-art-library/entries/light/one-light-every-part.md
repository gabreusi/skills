---
id: light/one-light-every-part
type: anti-pattern
always: true
title: "Every part of a piece is lit by one source: the same side, hardness and colour"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "a second source that is in the piece (a lamp, a fire)"
topic: [light, shading]
check: "Flag a highlight on another side than the rest, or a hard white streak in a soft light."
evidence:
  - look: "failed: a hard pale streak down a tube in filtered underwater light, the rest softly lit from above"
sources: [briefs/2026-12-13-sea-hero-owner-review]
failure_modes:
  - "A second light must be named and visible, and light its neighbours too."
---
Set the key light first; give every thing its highlight on that side, with that hardness and colour, and its shadow in the place's shadow colour.
