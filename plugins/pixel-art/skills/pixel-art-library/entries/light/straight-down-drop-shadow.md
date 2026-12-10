---
id: light/straight-down-drop-shadow
type: rule
title: On item sheets and UI, drop one flat shadow straight under every piece, whatever the light
scope:
  kind: [item, prop, ui, icon]
  view: any
  material: any
  colors: [10, 54]
  size: [9, 85]
  not_for:
    - scenes, where shadows follow the light
topic: [light, readability]
method: [parametric-spec, hand-grid]
numbers:
  - v: "one tone 0.09 L under the ground, 0.7-0.9x prop width, 8-12 px tall"
    basis: measured
  - v: "UI: 1-2 px of the outline near-black"
    basis: measured
evidence:
  - look: "one flat grey ellipse about 40x8 px directly under a 50-px globe lit from top left"
  - look: "1-2 px near-black row under each heart-capped bar, merged with its bottom outline"
sources: [ref-019, ref-025]
failure_modes:
  - "Per-item offsets make the set look unaligned."
---
Give every piece in a set the same flat shadow straight below it, one tone, touching or 1-2 px under its base.
