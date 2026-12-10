---
id: readability/hands-lightest-color
type: rule
title: Paint a small sprite's hands in its lightest color
scope:
  kind: [character]
  view: any
  material: [skin]
  colors: [8, 18]
  size: [13, 28]
  not_for:
    - "gloved or armored hands: lightest step of that material"
topic: [readability, detail-density]
method: [hand-grid]
numbers:
  - v: "hands ΔL >= 0.5 to the background"
    basis: target
evidence:
  - look: "2x2 pale peach hand at cols 118-119, rows 122-123, on the navy ground"
sources: [ref-102]
failure_modes:
  - "Mid-tone hands vanish and the pose loses its reach."
---
On sprites under about 30 px, give the hands the sprite's lightest skin tone so they read in every pose.
