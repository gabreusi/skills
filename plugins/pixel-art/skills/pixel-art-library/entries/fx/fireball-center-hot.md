---
id: fx/fireball-center-hot
type: rule
title: "Shade a fireball center-hot: yellow on each lobe's inner side, red on its outer edge"
scope:
  kind: [effect]
  view: any
  material: [fire]
  motion: [impact]
  colors: [6, 13]
  size: [29, 66]
  not_for:
    - "standing flames (fx/fire-bands-by-height)"
topic: [fx, shading]
light: [emissive]
method: [frame-by-frame]
numbers:
  - v: "red L 0.50, orange 0.67, yellow 0.94; white only 2x2 at the center"
    basis: measured
  - v: "smoke: one flat tone 0.08 L under the ground, behind the fire"
    basis: measured
evidence:
  - look: "right: 30x24 fireball, yellow inner sides, red outer rims, 2x2 white core, flat smoke behind"
sources: [ref-083]
failure_modes:
  - "A red rim all around each lobe reads as pillow shading."
---
Fill lobes orange, put yellow on the side facing the center and red on outer and lower edges, no red where lobes meet, white only at the core.
