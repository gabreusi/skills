---
id: fx/flash-fill-shrink-to-line
type: rule
title: "After a shine, flash the shape white, fill it light, then shrink to a line"
scope:
  kind: [item, icon, ui]
  view: any
  material: any
  motion: [loop]
  colors: [4, 7]
  size: [16, 80]
  not_for:
    - "hits: skip the fill"
topic: [fx, timing]
method: [procedural, palette-animation]
numbers:
  - v: "flash: all interior white, outline about L 0.9"
    basis: measured
  - v: "fill then 18%, 4% of it, centered, ending as a 2-px line"
    basis: measured
evidence:
  - look: "white bar with cream frame; yellow fill with white glints; 11x5 pill; 2x5 line"
sources: [ref-126]
failure_modes:
  - "A pure white outline loses the shape."
---
Make one frame all white inside with a near-white outline, fill one step lighter than the outline, then shrink the fill to a centered pill and a 2-px line.
