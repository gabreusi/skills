---
id: spacing/parts-lag-one-drawing
type: rule
title: Let face, hair tips and loose parts trail the body by one drawing
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [idle, secondary, jump]
  colors: [8, 24]
  size: [13, 46]
  not_for:
    - "rigid props with no loose parts"
topic: [spacing, cycle]
method: [frame-by-frame]
numbers:
  - v: "hair tuft and mouth keep their row 1 drawing"
    basis: measured
  - v: "slime: outline drops 1 px, face follows 1 step later"
    basis: measured
evidence:
  - look: "outline 1 px lower than f0, eyes unchanged"
  - look: "fall: hair spikes above the cap"
sources: [ref-074, ref-102]
failure_modes:
  - "Parts moving together read rigid."
---
When the outline moves, keep eyes, mouth and hair tips on their old rows for one drawing, then catch up; in a fall, push loose parts up.
