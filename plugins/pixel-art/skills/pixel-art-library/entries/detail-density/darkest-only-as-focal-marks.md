---
id: detail-density/darkest-only-as-focal-marks
type: rule
title: Spend the scene's darkest color only on 1-3 px marks of the focal subject
scope:
  kind: [scene, creature, character]
  view: any
  material: any
  colors: [27, 60]
  size: [134, 300]
  not_for:
    - "low-key or backlit scenes with dark masses"
topic: [detail-density, readability]
method: [hand-grid]
numbers:
  - v: "darkest L about .25 on eyes, horns, leg backs only"
    basis: measured
evidence:
  - look: "near-black only at horns, eyes, mouth, legs"
sources: [ref-035]
failure_modes:
  - "Dark contours on soft wool or terrain spread the contrast peak."
---
Leave soft masses unlined and put the darkest step last, as single marks on hard parts of the focal subject, so it holds the value-contrast peak.
