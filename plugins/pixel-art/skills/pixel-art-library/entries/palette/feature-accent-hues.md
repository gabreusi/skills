---
id: palette/feature-accent-hues
type: rule
title: Give each facial feature its own saturated hue, under 1% of the pixels, used nowhere else
scope:
  style: [anime]
  kind: [character]
  view: any
  material: any
  colors: [18, 69]
  size: [68, 300]
  not_for:
    - sprites near 32 px
topic: [palette, detail-density]
method: [hand-grid, parametric-spec]
numbers:
  - v: "iris C >= 0.16, mouth C >= 0.15; all accents under 1% of px"
    basis: measured
  - v: "blue 0.1%, purple 0.7%, gold 0.9%, within 20 px of the focus"
    basis: measured
evidence:
  - look: "red lips around a navy cavity"
  - look: "a blue iris beside a purple shadow on the upper lid"
sources: [ref-009, ref-024]
conflicts:
  - "single-warm-accent: one warm ramp when the focus is one object."
failure_modes:
  - "Accents leaking into cloth split the focus."
---
Keep the dominant family for hair and ground; give eyes, mouth and jewelry each a distinct saturated hue in tiny areas at the focus.
