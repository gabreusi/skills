---
id: form/groove-with-lit-lip
type: rule
title: Cut cracks and engravings as a dark 1-px line with a 1-px light lip on the lit side
scope:
  kind: [prop, item, tile]
  view: any
  material: [stone, metal]
  colors: [8, 22]
  size: [24, 72]
  not_for:
    - sprites near 24 px, which keep one crack per face at most
topic: [form, texture]
light: [key-top-left, key-top-right]
method: [hand-grid, parametric-spec]
check: "Each lip px lies on the light-facing side of its groove."
numbers:
  - v: "groove 2 steps below the face, lip 1 step above"
    basis: measured
  - v: "1-2 cracks per face"
    basis: guard
evidence:
  - look: "engraved 80K: dark strokes with yellow lips"
  - look: "top-face crack with pale lip pixels, rows 13-14"
sources: [ref-091, ref-133]
failure_modes:
  - "A lip on the shadow side flips the groove into a ridge."
---
Draw the cut in a step two below the face, then one lighter pixel beside each stroke on the side toward the light, so the mark reads as recessed without an outline.
