---
id: proportion/cute-face-low-eyes
type: rule
title: Make a cute face about as wide as tall, with the eyes low at 60-70% of its height
scope:
  style: [cute]
  kind: [character]
  element: face
  view: [front]
  material: any
  colors: [10, 21]
  size: [34, 75]
  not_for:
    - "regular adult faces (w/h 0.75-0.8)"
topic: [proportion]
method: [hand-grid]
numbers:
  - v: "face 50x47; eye centers at about 66% from the crown"
    basis: measured
  - v: "head 34 of 61 px (0.56); eye 6 px (12% of face)"
    basis: measured
evidence:
  - look: "round 50x47 face, 7x6 eyes in rows 28-33, small mouth"
sources: [ref-079]
failure_modes:
  - "Eyes above mid-face read adult."
conflicts:
  - "front-face-quarters: eyes 0.5 on a realistic head"
---
Give the head 45-56% of the figure height, a face box 1.0-1.1 wide per tall, and eye centers 60-70% down from the crown.
