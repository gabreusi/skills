---
id: readability/tiny-focal-off-hue-lightest
type: rule
title: Give a tiny subject in a one-hue scene an outside hue, the lightest pixel and the darkest field
scope:
  kind: [scene, creature]
  view: any
  material: any
  colors: [38, 84]
  size: [10, 22]
  not_for:
    - scenes with no dominant hue family
topic: [readability, palette]
method: [hand-grid]
check: "Focal box holds the max L and a neighbour below L 0.3; accent px elsewhere < 2%."
numbers:
  - v: "95% of px in a 60 deg band; subject hue 40+ deg outside"
    basis: measured
  - v: "focal L 0.98 beside L 0.24"
    basis: measured
evidence:
  - look: "11x15 px cyan bird, orange beak, white eye ring, on a near-black pane amid greens"
sources: [ref-008]
failure_modes:
  - "Accent hues spread over the scene hide the subject."
---
Keep the scene in one hue family; give the small subject a hue outside it, the lightest pixel, a place on the darkest field, and draw it last.
