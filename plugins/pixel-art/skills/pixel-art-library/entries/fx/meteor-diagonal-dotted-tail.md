---
id: fx/meteor-diagonal-dotted-tail
type: rule
title: Draw a meteor as a 2-px 1:1 diagonal with a white head, fading down its ramp into a dotted tail
scope:
  kind: [effect]
  view: any
  material: [emissive]
  colors: [21, 46]
  size: [23, 52]
  not_for:
    - day skies
topic: [fx, aa]
light: [night, emissive]
method: [parametric-spec, hand-grid]
numbers:
  - v: "2x2 white head in a 1-px light ring; 2-px body for 60% of the length; about 35 px"
    basis: measured
  - v: "last third: single px every 2 px along the diagonal"
    basis: measured
evidence:
  - look: "white-pink head lower right, magenta 2-px body, dark purple single dots spaced out to the upper left"
sources: [ref-038]
failure_modes:
  - "Anti-aliased or off-angle trails turn to mush."
---
Keep the trail on an exact 1:1 diagonal with no AA; step it darker down the emitter ramp from the head and break the end into spaced dots.
