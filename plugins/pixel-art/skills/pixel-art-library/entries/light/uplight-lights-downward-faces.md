---
id: light/uplight-lights-downward-faces
type: rule
title: Under a light from below, highlight only downward faces and sink the head top to the darkest step
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 18]
  size: [30, 67]
  not_for:
    - daylit scenes
topic: [light, shading]
light: [uplight]
method: [parametric-spec, hand-grid]
numbers:
  - v: "highlight groups 9x9 px on the chest and 6x7 on the face"
    basis: measured
evidence:
  - look: "light greens under chin, collar and chest folds; dark crown"
sources: [ref-099]
failure_modes:
  - "Following the outline with the light band turns it into pillow shading."
---
Light the chin underside, brow and cheek bottoms, collar and fold undersides in one light hue; keep the head top and upward planes in the darkest step.
