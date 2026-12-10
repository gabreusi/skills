---
id: form/bare-tree-fork-tiers
type: rule
title: Grow a bare tree as 4-5 tiers of 2-3-arm forks, width falling per tier
scope:
  kind: [prop, scene]
  view: any
  material: [bark]
  colors: [4, 7]
  size: [73, 163]
  not_for:
    - "16-px trees: two tiers"
topic: [form, silhouette]
method: [procedural, vector-raster]
numbers:
  - v: "tier-1 arms 25-35 px; children 0.3-0.6 as long, 15-45 deg off"
    basis: measured
  - v: "width 9 waist, 3-4, 2, 2, 1 px"
    basis: measured
  - v: "root flare 4-5x the waist"
    basis: measured
evidence:
  - look: "each fork tier drawn in its own colour, thinner at every tier"
  - look: "the trunk narrows to about 9 px, then the roots flare to 44 px"
sources: [ref-139]
failure_modes:
  - "Fixed angles look mechanical; crossing arms make blobs."
---
From a flared trunk wedge, fork recursively: 2-3 arms per fork, jittered length and angle, one integer width per tier, 1-px gap between siblings; stop under 2 px.
