---
id: depth/vary-repeated-background-shapes
type: anti-pattern
title: Vary repeated background shapes in shape, size and depth layer
scope:
  kind: [scene]
  view: any
  material: any
  colors: [5, 45]
  size: [80, 384]
  not_for:
  - tiles meant to repeat exactly
topic: [depth, composition]
method: [procedural, stamp-cluster]
check: Flag a silhouette period repeating 3+ times with under 15% size change.
numbers:
  - v: "2-3 depth layers, a value step apart"
    basis: target
evidence:
  - look: "pine row: similar sizes, one layer, one value"
  - look: "varied towers; back rows darker, duller"
sources: [briefs/the-listener-under-the-ice, briefs/the-listener-under-the-ice, ref-128]
failure_modes:
- A fixed-step primitive reads as a stamp row.
---
Stack background repeats (trees, rocks, buildings) in 2-3 layers, each a value step nearer the backdrop; vary every instance's width, height and top.
