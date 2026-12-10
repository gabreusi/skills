---
id: form/color-only-cavity
type: rule
title: Mark a small dent or socket with 1-2 dark pixels, no outline
scope:
  kind: [item, prop, creature]
  view: any
  material: any
  colors: [10, 21]
  size: [8, 24]
  not_for:
  - cavities wider than about 4 px, which need their own shading
topic: [form, readability]
method: [hand-grid]
numbers:
  - v: "2 pixels of the darkest plum (#46293e) at the stem base"
    basis: measured
evidence:
  - look: "stem cavity is two dark pixels with no contour"
sources: [ref-004]
failure_modes:
- Outlining a tiny cavity turns it into a hole or a ring.
---
Show where a stem enters, an eye socket or a dimple with 1-2 pixels of the darkest ramp color and no outline around them.
