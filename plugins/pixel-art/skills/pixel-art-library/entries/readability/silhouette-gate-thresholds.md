---
id: readability/silhouette-gate-thresholds
type: rule
title: Pass a character's one-color mask at 1x before detail - limb gaps, protruding traits, area kept
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 16]
  size: [16, 64]
  not_for:
    - "busts and portraits"
topic: [readability, silhouette]
method: [hand-grid, index-buffer]
numbers:
  - v: "gaps between limbs 1+ px; traits protrude 2+ px"
    basis: target
  - v: "final area -1% to +7% of the mask (gate -5% to +10%)"
    basis: measured
evidence:
  - look: "3 navy masks on a two-tone ground: knight with sword hilt, tentacled creature, round robot"
sources: [ref-073]
failure_modes:
  - "Hair or weapons added outside the mask break the read."
---
Draw the figure as one flat color, check it at 1x, open gaps and push traits out; then detail only inside the mask.
