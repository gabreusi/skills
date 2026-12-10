---
id: fx/sparse-slowing-sparks
type: rule
title: "Keep decay sparks few and slowing: single pixels, steps shrinking each frame"
scope:
  kind: [effect]
  view: any
  material: any
  motion: [impact]
  colors: [8, 16]
  size: [22, 49]
  not_for:
    - "dust or debris bursts"
topic: [fx, spacing]
method: [procedural]
numbers:
  - v: "3-10 single px per frame, moving at most 1 px"
    basis: measured
  - v: "trail steps 16, 16, 5, 17, 6, 5, 6, 5, 3, 2, 1, 2 px"
    basis: measured
evidence:
  - look: "about 10 lone 1-2 px yellow sparks over 50x40 px"
sources: [ref-103]
failure_modes:
  - "Dense or fast sparks read as noise."
---
After a burst show at most about ten single-pixel sparks and shrink each one's step by a steady factor until it drifts 1 px.
