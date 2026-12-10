---
id: shading/blade-bevel-bands
type: rule
title: Shade a straight blade as full-length bands along its grind, not as a rounded form
scope:
  kind: [item]
  view: [side]
  material: [metal]
  colors: [9, 19]
  size: [105, 235]
  not_for:
    - "16 px sword icons"
    - "round metal bodies"
topic: [shading, form]
method: [parametric-spec, hand-grid]
numbers:
  - v: "2-4 runs, 1-3 px tall, whole blade length minus the taper"
    basis: measured
evidence:
  - look: "gray blade in long horizontal bands, a dark 1-px fuller line in the middle"
  - look: "curved blade: bands follow the spine; hamon a stepped two-value edge"
sources: [ref-135]
failure_modes:
  - "Bands not offset by a curved spine break the blade."
---
Run 2-4 bands the length of the blade: a dark 1-px fuller line for fullered blades, light-over-mid halves for ridged ones.
