---
id: light/rim-inside-outline-dark-gap
type: rule
title: On outlined bodies, run a 1-px rim inside the contour opposite the key
scope:
  kind: [prop, scene]
  view: any
  material: any
  colors: [4, 36]
  size: [49, 253]
  not_for:
    - unoutlined sprites
topic: [light, outline]
light: [rim, key-top-left]
method: [parametric-spec, hand-grid]
numbers:
  - v: "planet: 1-px mid-light step inside black, 1 dark band between"
    basis: measured
  - v: "trunk: 59 px of blue L .33 h 266 in 1-2 px dashes"
    basis: measured
evidence:
  - look: "planet: orange px inside the black right edge"
  - look: "trunk: blue dashes on the right edge"
sources: [ref-130, ref-142]
failure_modes:
  - "A rim all round reads as a second outline."
---
Add the rim after the outline, tinted by the nearest other light, with one dark step between rim and lit body.
