---
id: light/specular-highlight-placement
type: rule
title: Place a 2-3 px near-white specular 1 px in from the lit contour
scope:
  kind: [item, prop, creature]
  view: any
  material: [fruit, slime, glass, gem, water]
  colors: [9, 25]
  size: [8, 48]
  not_for:
  - matte
  - metal
topic: [light, shading]
light: [key-top-left]
method: [hand-grid]
numbers:
  - v: "2-3 px of L about 0.88, hue about +20 deg from the midtone"
    basis: measured
  - v: "30-32 px items 3x3-4x4, 3+ px in; drop 2x2, under 1% of area"
    basis: measured
evidence:
  - look: "3-px L highlight off the outline"
  - look: "3x3 cream in a salmon blob"
sources: [ref-004, ref-068, ref-131, ref-143]
failure_modes:
- On the outline or off-grid it reads as a hole or smear.
---
Hand-place the specular last: 2-3 px of a near-white tint of the light branch, inset toward the light, never on the outline.
