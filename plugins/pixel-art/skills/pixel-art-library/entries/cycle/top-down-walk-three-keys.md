---
id: cycle/top-down-walk-three-keys
type: rule
title: Key a top-down walk on stride, passing and down poses
scope:
  kind: [character]
  view: [three-quarter, top-down]
  material: any
  motion: [walk]
  colors: [10, 22]
  size: [17, 37]
  not_for:
    - "quadrupeds; bobs of 4+ px at 25 px"
topic: [cycle, spacing]
method: [frame-by-frame]
numbers:
  - v: "height 25, 23, 21 px at stride, passing, down"
    basis: measured
  - v: "stride: lead foot 3-4 px low, other hand 4-5 px up"
    basis: measured
  - v: "bob 2 px facing, 1 px going away; 200 ms/key"
    basis: measured
evidence:
  - look: "down: head top row 5 (stride row 3), feet close"
sources: [ref-138]
failure_modes:
  - "Hands in the tunic tone vanish (keep +0.15 L)."
---
Per step draw stride (tallest, lead foot low, other hand up), passing, and down (4 px shorter, feet close).
