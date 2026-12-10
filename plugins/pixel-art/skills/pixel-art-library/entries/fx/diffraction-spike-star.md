---
id: fx/diffraction-spike-star
type: rule
title: Draw a bright star as a white core with 1-px 2:1 diffraction spikes in alternating blues
scope:
  kind: [effect, scene]
  view: any
  material: [emissive]
  colors: [33, 73]
  size: [9, 195]
  not_for:
    - "planets and lit forms: this is a point-light vocabulary"
topic: [fx, light]
light: [emissive]
method: [procedural, hand-grid]
numbers:
  - v: "core radius r 1-3; vertical spike 5r-25r; diagonals 2:1 at 0.8x; horizontal streak 1.0x"
    basis: measured
  - v: "white first 30%, then two blues every 1-2 px, last 15% with gaps"
    basis: measured
evidence:
  - look: "white column, 2:1 diagonals in sky/royal blue, spectral row"
sources: [ref-054]
failure_modes:
  - "Anti-aliased spikes or identical pasted stamps look machine-made."
---
Use integer stair steps, no AA; jitter each copy's spike lengths by 1 px and swap its blue order.
