---
id: light/rim-by-facing-and-distance
type: rule
title: On a dark silhouette, rim only edges facing a colored light, fading by distance
scope:
  kind: [scene, character, prop, vehicle]
  view: any
  material: any
  colors: [12, 124]
  size: [97, 294]
  not_for:
    - daylight
topic: [light, silhouette]
light: [rim, night, emissive]
method: [procedural, vector-raster]
numbers:
  - v: "3-4 steps: top < 20 px from source, mid < 50, dark < 80"
    basis: measured
  - v: "lit px < 5% of the shape"
    basis: measured
  - v: "normal . light > 0.3"
    basis: guard
  - v: "car: 1-px sky-hue rims, up-facing edges only"
    basis: measured
evidence:
  - look: "a 1-px red rim only along the top edges of head and shoulders"
  - look: "the car's edge carries a warm rim on one side, cyan on the other"
  - look: "magenta rim only on the skull's left and top, toward the moon"
sources: [ref-013, ref-050, ref-038, ref-034]
failure_modes:
  - "Rim on every edge gives a pillow halo."
---
Fill dark; tint light-facing edges in the light's hue, dimmer with distance.
