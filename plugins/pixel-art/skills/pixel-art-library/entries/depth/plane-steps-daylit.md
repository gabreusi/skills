---
id: depth/plane-steps-daylit
type: rule
title: In a daylit side-view scene, raise value and chroma one step per plane from far to near
scope:
  kind: [scene]
  view: [side]
  material: any
  colors: [13, 28]
  size: [64, 256]
  not_for:
    - backlit dusk (near planes go near-black)
    - night scenes (fade toward the sky value)
topic: [depth, composition]
light: [diffuse, key-top]
method: [vector-raster, procedural]
numbers:
  - v: "far L 0.297 C 0.046 to near L 0.743 C 0.186; hue far 245-275, mid 145-200, prop 25-60"
    basis: measured
  - v: "planes 0.1+ L apart; far plane 0.15+ L from the sky"
    basis: measured
evidence:
  - look: "navy ridge, teal hills, bright near grass"
sources: [ref-111]
failure_modes:
  - "Far planes faded to the sky value flatten the stack."
---
Give each plane 1-2 flat colors: farthest darkest, coolest, least saturated; each nearer plane lighter and more saturated; focal prop warm. No outlines between planes.
