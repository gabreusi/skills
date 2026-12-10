---
id: fx/impact-contact-burst
type: rule
title: On contact, flash, puff and throw debris in page colors, all shrinking after
scope:
  kind: [effect]
  view: any
  material: any
  motion: [impact, hit]
  colors: [8, 18]
  size: [24, 63]
  not_for:
    - "fist on a door: no loose material, no debris"
topic: [fx]
method: [frame-by-frame, procedural]
numbers:
  - v: "flash ellipse in the lightest color, smoke arcs in a mid neutral, 3-6 debris px, 1 shard up and down over 5 frames"
    basis: measured
  - v: "changed px 759 to 141 over 5 frames after contact"
    basis: measured
  - v: "2x2-2x4 fleck keeps flying 2-3 frames after the body reverses"
    basis: measured
evidence:
  - look: "pale fleck left of the face"
sources: [ref-100, ref-096]
failure_modes:
  - "New saturated particle hues break unity."
---
Make the effect largest on contact, using colors already in the scene, then shrink it every frame; give particles their own velocity.
