---
id: detail-density/feature-priority-by-height
type: rule
title: Let a face's height decide how many features it gets; the eyes always stay
scope:
  kind: [character, creature, item]
  view: [front, side]
  material: [bone]
  colors: [2, 15]
  size: [5, 84]
  not_for:
    - "realistic heads: the order is skull anatomy"
topic: [detail-density, readability]
method: [hand-grid]
numbers:
  - v: "under 10 px eyes (+1-px nose); 10-20 px + cheeks, teeth row; 30+ px all"
    basis: measured
  - v: "tiny skulls about 7 px, 3-5 colors; front skull 56 px, 9"
    basis: measured
evidence:
  - look: "7-12 px skulls: two dark eye holes, optional 1-px nose, no teeth or jaw"
sources: [ref-127]
failure_modes:
  - "Every feature at 10 px turns the face to noise."
---
Spend the rows you have on what identifies the face: dark eyes at any height, the planes that show its turn once there is room, and small bones only on large heads.
