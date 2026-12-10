---
id: light/cast-shadow-darkest-at-contact
type: rule
title: Ground a round object with a flat cast shadow darker than its form shadow
scope:
  kind: [item, prop]
  view: any
  material: any
  colors: [9, 19]
  size: [21, 46]
  not_for:
    - glowing items (light/tinted-cast-shadow)
topic: [light, shading, outline]
light: [key-top-left, key-top-right]
method: [parametric-spec, hand-grid]
check: "No outline px touches both the body and the cast shadow."
numbers:
  - v: "ellipse about 1.25x object width, half its height, opposite the light"
    basis: measured
  - v: "L 0.24 vs core 0.48; 3 tones to 0.31 outward"
    basis: measured
evidence:
  - look: "graded navy shadow, no outline at contact"
sources: [ref-131]
failure_modes:
  - "A lighter or detached shadow floats the object."
---
Draw the cast shadow as a flat ellipse touching the base, darker than any body tone and lightening in steps outward; drop the outline where body meets shadow.
