---
id: palette/warm-accent-off-focal-at-night
type: rule
title: In a cool night interior, put the warm accent on secondary sources and props, not the focal figure
scope:
  kind: [scene]
  view: any
  material: any
  colors: [6, 57]
  size: [133, 330]
  not_for:
    - warm-keyed or daylit scenes
topic: [palette, composition]
light: [night, emissive]
method: [index-buffer, parametric-spec]
conflicts:
  - "palette/single-warm-accent puts it on the focal element"
numbers:
  - v: "warm on 6+ objects across all thirds, 2-5% of px"
    basis: target
  - v: "one 4-step warm ramp, L .27-.64, on the lamp; under 2%"
    basis: measured
evidence:
  - look: "tan lamp and shelf edge on black"
  - look: "a small peach lamp beside a cyan window in a dark room"
sources: [ref-007, ref-049]
failure_modes:
  - "Warm spread over large areas breaks the cool key."
---
Keep the room cool; put one small warm ramp on the lamp and scattered props.
