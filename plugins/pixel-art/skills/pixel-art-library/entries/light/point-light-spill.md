---
id: light/point-light-spill
type: rule
title: Draw a point light as core plus ring, and recolor the nearest surface it faces
scope:
  kind: [scene, prop]
  view: any
  material: [emissive, fire]
  colors: [6, 75]
  size: [8, 225]
  not_for:
    - daylit scenes
topic: [light, shading]
light: [emissive, dusk]
method: [hand-grid, parametric-spec]
numbers:
  - v: "core 1-4 px L 0.9, 1-px ring L 0.75; facing surface: a 1-px column of 3-4 steps over 10-15 px"
    basis: measured
  - v: "neon: core L .88, ring C .15-.19, darker outer ring"
    basis: measured
evidence:
  - look: "yellow core, peach ring, olive column down the pole"
  - look: "gold fill, teal tube, orange rings"
sources: [ref-042, ref-085, ref-050]
failure_modes:
  - "A source with unlit surroundings reads as a sticker."
---
Give each light a pale core and a 1-px saturated ring; recolor the facing surface with a short ramp fading with distance.
