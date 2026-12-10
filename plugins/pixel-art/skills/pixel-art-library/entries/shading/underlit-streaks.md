---
id: shading/underlit-streaks
type: rule
title: After sunset, light thin cloud streaks from below
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [11, 24]
  size: [100, 225]
  not_for:
    - daylit cumulus (see shading/cloud-by-hue)
topic: [shading, light]
light: [dusk, backlight]
method: [procedural, hand-grid]
numbers:
  - v: "3 stacked tones, darkest on top, warmest as a 1-3 px underside; streaks 2-6 px tall, 20-60 px long"
    basis: measured
evidence:
  - look: "grey-violet cloud streaks with brick-red undersides only"
sources: [ref-042]
failure_modes:
  - "Top-lit streaks contradict a sun below the horizon."
---
Draw each streak as a long horizontal stack: dark cool body on top, a mid tone, and the warmest sky color along the underside.
