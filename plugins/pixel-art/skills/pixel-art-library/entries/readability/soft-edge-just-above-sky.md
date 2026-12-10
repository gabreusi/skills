---
id: readability/soft-edge-just-above-sky
type: rule
title: End a cloud's shadow side in a fringe just above the sky's value, in the sky's hue
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [7, 15]
  size: [87, 195]
  not_for:
    - dusk or backlit clouds darker than the sky
topic: [readability, palette]
light: [key-top-left]
method: [parametric-spec]
numbers:
  - v: "fringe L sky + .03-.05, sky hue; lit side white on sky"
    basis: measured
  - v: "no cloud pixel darker than the sky"
    basis: guard
evidence:
  - look: "right edge: blue fringe one step over the sky"
  - look: "wisps between sky and shadow tone"
sources: [ref-076]
failure_modes:
  - "A fringe darker than the sky reads as an outline."
---
Let the shadowed edge dissolve: its last tone sits just above the sky in the sky's hue; only the lit side meets the sky with full white.
