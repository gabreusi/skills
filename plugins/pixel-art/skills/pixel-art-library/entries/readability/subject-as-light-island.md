---
id: readability/subject-as-light-island
type: rule
title: Make the subject the lightest mass inside a mid-dark ground, under a light sky
scope:
  kind: [scene]
  view: any
  material: any
  colors: [27, 60]
  size: [134, 300]
  not_for:
    - "night scenes: invert to light subjects under a dark sky"
    - "a dark subject such as a tree: separate by value from its ground instead"
topic: [readability, composition]
light: [diffuse]
method: [parametric-spec, paint-downscale]
numbers:
  - v: "wool L .76-.87 on ground L .40-.57"
    basis: measured
  - v: "a 2-value cut near L .70 isolates only subject and sky"
    basis: measured
evidence:
  - look: "flock as white islands in the black land"
sources: [ref-035]
failure_modes:
  - "Subjects at the ground's value vanish at glance size."
---
Keep the land in the middle values and the subject above them, so a 2-value test shows only sky and subject light.
