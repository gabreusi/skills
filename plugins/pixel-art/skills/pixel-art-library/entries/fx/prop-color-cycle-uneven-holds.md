---
id: fx/prop-color-cycle-uneven-holds
type: rule
title: Make an interactive prop pulse by cycling 4 color states with a long rest on the base state
scope:
  kind: [prop, tile]
  view: any
  material: any
  motion: [loop]
  style: [8-bit, low-color]
  colors: [8, 16]
  size: [11, 24]
  not_for:
    - decorative props that must not draw the eye
topic: [fx, readability, palette]
method: [palette-animation]
numbers:
  - v: "base 6 frames, mid 2, dark 2, mid 2 at 80 ms: about 0.9 s"
    basis: measured
evidence:
  - look: "frames 77-80: 16-px block goes dark brown, mid brown, then bright orange with its glyph"
sources: [ref-036]
failure_modes:
  - "Equal holds read as a blink, not a pulse."
---
Swap the prop's fill through base, mid, dark, mid colors on fixed pixels, resting about half the cycle on the base state.
