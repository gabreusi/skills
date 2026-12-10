---
id: form/icicles-under-overhangs
type: rule
title: Hang 1-px icicles under every overhang, irregularly spaced, with a darker tip
scope:
  kind: [prop, scene]
  view: any
  material: [ice, snow]
  colors: [8, 16]
  size: [24, 184]
  not_for:
    - uniform rows, which read as a comb
topic: [form, detail-density]
method: [procedural, hand-grid]
numbers:
  - v: "2-6 px long at 130 px scale; spaced 3-12 px; tip 1 step darker"
    basis: measured
evidence:
  - look: "1-px white spikes under the cap, each ending in a blue pixel"
sources: [ref-098]
failure_modes:
  - "Equal length and spacing look stamped."
---
Draw icicles last as 1-px vertical lines under caps, jittering length and spacing, each ending in a pixel one step darker; scale length with the object.
