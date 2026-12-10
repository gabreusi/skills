---
id: detail-density/overexposed-light-drops-detail
type: rule
title: Paint full light or glare in its top 2-3 steps without texture; keep detail in half-light
scope:
  kind: [scene]
  view: any
  material: any
  colors: [40, 163]
  size: [169, 576]
  not_for:
    - "sprites under 32 px"
topic: [detail-density, light]
light: [key-side, backlight, emissive]
method: [parametric-spec, paint-downscale]
numbers:
  - v: "lit zones 2-3 colors per 16x16, half-lit 10-15"
    basis: target
evidence:
  - look: "sunlit wall flat yellow, bricks as 1-px ochre lines"
  - look: "back bottles washed to pastel; front row keeps labels"
sources: [ref-003, ref-005]
failure_modes:
  - "Texture in full light reads as noise."
---
Fill the brightest zone with the top 2-3 steps, seams 1 px one step down; put clusters in half-light. A crowded far area may vanish in glare except its front row.
