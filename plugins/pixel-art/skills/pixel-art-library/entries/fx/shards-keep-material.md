---
id: fx/shards-keep-material
type: rule
title: "Make shards in the object's outline and colors; flat while fast, shaded once slow"
scope:
  kind: [prop, item]
  view: any
  material: any
  motion: [impact]
  colors: [12, 25]
  size: [12, 60]
  not_for:
    - "dust or liquid splashes"
topic: [fx, cluster]
method: [frame-by-frame, procedural]
numbers:
  - v: "at most 15 shards for a 20 px object, none under 3x3"
    basis: guard
  - v: "one piece at least 25% of the area or in a unique color"
    basis: measured
evidence:
  - look: "brown shards 3-9 px, each with a dark outline and 2-3 tones, no two alike"
sources: [ref-070]
failure_modes:
  - "Rotated shard sprites break the 1-px outline."
---
Outline every fragment in the object's outline color, vary their shapes, keep one large trackable piece, and add the highlight only when it slows.
