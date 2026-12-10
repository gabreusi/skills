---
id: light/sky-color-on-up-faces
type: rule
title: Paint upward-facing edges, water and roads with the sky's own hue
scope:
  kind: [scene]
  view: any
  material: [stone, water, building, ground]
  colors: [22, 78]
  size: [134, 375]
  not_for:
    - "night scenes"
topic: [light, palette]
light: [diffuse, key-top-left, key-top-right]
method: [parametric-spec, hand-grid]
numbers:
  - v: "rock rims, lit wall: sky hex #99c9bd"
    basis: measured
  - v: "stream 2-4 px: sky light on the near side, dark violet bank far"
    basis: measured
  - v: "road: sky hue 270-300 at C .03-.04, L .22-.41"
    basis: measured
evidence:
  - look: "the rocks' upward faces take the teal of the sky"
  - look: "a stream 2-4 px wide repeats the pale sky colour"
sources: [ref-027, ref-035, ref-026]
failure_modes:
  - "Local-hue water looks pasted on."
---
Reuse the sky hex on up-facing faces and still water; give large flat grounds the sky hue, desaturated.
