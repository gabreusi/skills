---
id: form/joined-where-they-touch
type: rule
always: true
title: "Where two things touch, draw the join: which is in front, the grip, the contact shadow"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "things that float by design"
topic: [form, readability]
check: "At every contact look for an overlap edge and a darker contact row; flag a thing that only abuts another or rests on nothing."
numbers:
  - v: "contact shadow 1-2 px in the darkest step of the lower thing's ramp"
    basis: target
evidence:
  - look: "failed: a mouthpiece beside a flat character's mouth, no lip over it, no shadow: it does not seem attached"
sources: [briefs/2026-12-13-sea-hero-owner-review]
failure_modes:
  - "A heavy black line at the join reads as a gap."
---
Say which is in front, wrap the holder around the held (lips, fingers, a strap), shade under what rests, and draw both in one view.
