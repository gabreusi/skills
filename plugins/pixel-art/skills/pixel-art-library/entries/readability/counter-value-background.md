---
id: readability/counter-value-background
type: rule
title: Put a dark background behind the subject's lit side and a light one behind its shadow side
scope:
  kind: [character, creature, item, prop]
  view: any
  material: any
  colors: [8, 18]
  size: [30, 100]
  not_for:
    - night scenes with no bright backdrop
    - groups (split per figure)
topic: [readability, composition, light]
light: [key-side]
method: [parametric-spec, index-buffer]
numbers:
  - v: "lit skin L 0.773 on bg 0.331; shadow L 0.309 on bg 0.566"
    basis: measured
evidence:
  - look: "lit cheek on dark teal; shadow side on bright green"
sources: [ref-099]
failure_modes:
  - "A split unrelated to the terminator reads as a pasted backdrop."
---
Split the background along the subject's terminator: darker than the lit side behind it, lighter than the shadow side behind that, so value alone draws the silhouette.
