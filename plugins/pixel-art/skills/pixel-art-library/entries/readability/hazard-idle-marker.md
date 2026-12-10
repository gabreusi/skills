---
id: readability/hazard-idle-marker
type: rule
title: Keep one saturated mark lit on every hazard at rest
scope:
  kind: [prop]
  view: any
  material: any
  colors: [14, 30]
  size: [24, 60]
  not_for:
    - "decorative props"
topic: [readability, palette]
method: [hand-grid]
numbers:
  - v: "spike trap 3 px tall at rest; its orange slot row carries the read"
    basis: measured
evidence:
  - look: "gray spikes over a black plate with an orange-red glowing slot row"
  - look: "crusher at rest: dark red eye in a gray block"
sources: [ref-095]
failure_modes:
  - "A retracted trap in wall colors is invisible."
---
Give each dangerous prop at least one saturated row or eye that stays visible while it is idle; keep metal chroma low so the mark stands out.
