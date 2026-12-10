---
id: process/furniture-four-pass-build
type: rule
title: Give furniture two flat tones first; keep the darkest step for its recesses
scope:
  kind: [prop, scene]
  view: [front]
  material: [wood, metal]
  colors: [20, 43]
  size: [10, 50]
  not_for:
    - "organic props such as plants"
topic: [process, detail-density]
method: [parametric-spec, hand-grid]
numbers:
  - v: "bookshelf 5, 6, 7, 11 colors as detail was added"
    basis: measured
evidence:
  - look: "plum body, lighter brown side panel, no detail"
  - look: "dark shelf recesses holding small books and figurines"
sources: [ref-106]
failure_modes:
  - "Small props before the recesses lose their ground."
---
Two flat tones one step apart should already read as the piece. Keep the darkest step for recesses and other ramps for 1-4 px objects on it; leave background pieces at the two tones.
