---
id: detail-density/colors-and-face-by-height
type: rule
title: Cut a figure's colors with its height; below about 20 px make the face a void with eyes
scope:
  kind: [character]
  view: [front]
  material: any
  colors: [10, 17]
  size: [11, 32]
  not_for:
    - "slimes and props: keep 1-px eyes to about 12 px"
topic: [detail-density, readability]
method: [hand-grid]
numbers:
  - v: "about 17 colors at 32 px, 14 at 21, 10-11 at 11-18"
    basis: measured
evidence:
  - look: "hooded figure at 7 sizes; at about 18 px and below the face is dark with two red pixels"
sources: [ref-118]
failure_modes:
  - "Dropping identifying features too early loses who it is."
---
Scale the palette down with height and keep the identifying marks (hood shape, eyes, weapon); under about 20 px paint the face as a dark void plus two 1-px eyes.
