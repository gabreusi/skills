---
id: shading/two-circle-offset-shadow
type: rule
title: Shade a round body by subtracting an offset copy of its disc
scope:
  kind: [prop, scene, item]
  view: any
  material: any
  colors: [4, 7]
  size: [16, 96]
  not_for:
    - "ringed planets (add the ring's shadow)"
topic: [shading, form]
light: [key-top-left]
method: [vector-raster, parametric-spec]
numbers:
  - v: "light disc offset 20-35% of the radius toward the light"
    basis: measured
  - v: "4-step ramp L .31/.43/.62/.77, hue +70 deg toward the light"
    basis: measured
evidence:
  - look: "73-px disc: pink lit oval offset up-left, purple crescent right and bottom"
sources: [ref-130]
failure_modes:
  - "A centred light disc gives pillow shading."
---
Fill the disc in the light tone, keep a same-size disc shifted toward the light, and paint the remainder as shadow; add ramp steps by distance from the light centre.
