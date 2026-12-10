---
id: texture/water-bands-with-dashes
type: rule
title: Paint calm side-view water as 2-3 flat bands broken by rows of short lighter dashes
scope:
  kind: [scene]
  view: [side]
  material: [water]
  colors: [43, 96]
  size: [171, 384]
  not_for:
    - perspective seas (depth/row-spacing-grows-toward-viewer)
topic: [texture, depth]
method: [procedural, hand-grid]
numbers:
  - v: "dashes 1-3 px long, 0.2 L lighter, 3-8 px apart in rows"
    basis: measured
evidence:
  - look: "3 flat blue bands under a 3-9 px shore strip; rows of 2-3 px pale dashes about 4 px apart"
sources: [ref-058]
failure_modes:
  - "Bare bands read as banding; random specks as noise."
---
Lay the water as 2-3 full-width flat bands, then break them with rows of short horizontal dashes in one lighter blue.
