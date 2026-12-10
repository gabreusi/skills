---
id: process/lock-silhouette-mask
type: rule
title: Fix the silhouette in one flat color first; later passes only recolor inside it
scope:
  kind: [prop, item]
  view: any
  material: any
  colors: [4, 49]
  size: [28, 163]
  not_for:
    - "last-pass spray, sparkles, twig tips"
topic: [process, silhouette]
method: [index-buffer, vector-raster]
numbers:
  - v: "ref-139: both versions share the 67x109 box"
    basis: measured
  - v: "gems: same bbox in all 5 steps"
    basis: measured
  - v: "potion: 652 fg px in all 9 panels"
    basis: measured
evidence:
  - look: "flat fills with black facet lines"
  - look: "the tree as one black shape, with the fork tiers marked over it"
sources: [ref-139, ref-089, ref-144, ref-114]
failure_modes:
  - "Shading passes that grow the edge blur the read."
---
Render the shape in one color, check size, holes and pose at 1x, then use it as a mask that later passes recolor but never grow.
