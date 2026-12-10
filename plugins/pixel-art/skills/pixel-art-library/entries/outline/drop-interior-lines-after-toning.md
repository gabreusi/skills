---
id: outline/drop-interior-lines-after-toning
type: rule
title: Once faces are toned, delete interior lines between them; keep only the outer contour
scope:
  kind: [prop, item, tile]
  view: any
  material: any
  colors: [5, 22]
  size: [24, 72]
  not_for:
    - faces on the same ramp step, or overlapping separate parts
topic: [outline, shading]
method: [parametric-spec, vector-raster]
check: "Flag interior line px whose two sides differ by more than 0.1 L."
numbers:
  - v: "delete where the two sides differ by > 0.1 L"
    basis: target
  - v: "black px 153 -> 101 at deletion"
    basis: measured
evidence:
  - look: "the cube's faces meet by value only, with no lines between them"
  - look: "three gold faces, no line between them"
sources: [ref-133, ref-091, ref-090]
failure_modes:
  - "Left-in lines make the prop read as a diagram."
---
Use lines only to block in faces; after each face has its tone, remove line pixels with interior on both sides, and let value steps carry the edges.
