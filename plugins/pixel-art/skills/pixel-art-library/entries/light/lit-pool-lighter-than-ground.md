---
id: light/lit-pool-lighter-than-ground
type: anti-pattern
title: A pool of light must be lighter than the ground it lands on
scope:
  kind: [scene]
  view: any
  material: any
  colors: [16, 57]
  size: [107, 384]
  not_for:
  - neon on a brighter ground
topic: [light, palette]
light: [emissive, night, dusk]
method: [index-buffer, parametric-spec]
check: Flag pools not 0.05 L lighter than the ground ring around them.
numbers:
  - v: "test: warm spill darker than the snow it lit"
    basis: measured
  - v: "lamp pool a flat triangle, one lit color plus one lower step"
    basis: measured
evidence:
  - look: "the tent's orange light spills onto the snow, lighter than the ground around it"
  - look: "flat mauve-grey pool on a teal desk"
sources: [briefs/the-listener-under-the-ice, ref-049]
failure_modes:
- A spill darker than its ground reads as a stain.
---
Take the pool color from the ground's ramp, a step or more lighter, toward the source hue.
