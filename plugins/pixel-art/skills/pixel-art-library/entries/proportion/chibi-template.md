---
id: proportion/chibi-template
type: rule
title: Build a tiny humanoid with a head (and headgear) of half to two thirds of its height
scope:
  style: [chibi]
  kind: [character]
  view: [front]
  material: any
  colors: [10, 24]
  size: [6, 25]
  not_for:
    - threatening enemies; it reads cute
topic: [proportion, detail-density]
method: [hand-grid]
numbers:
  - v: "15x17: head 11-12 rows; body 4-5; 1-px legs, 1-px gap"
    basis: measured
  - v: "8-10 px tall: head plus headgear 35-70% of height"
    basis: measured
evidence:
  - look: "big heads, stub legs, no mouths"
sources: [ref-056, ref-057]
conflicts:
  - "figure-head-count: realistic figures."
failure_modes:
  - "Adult proportions leave a 2-3 px head."
---
Give the head most rows, the body a few, legs 1-px stubs; omit mouth, nose and fingers; end limbs in one skin or boot pixel.
