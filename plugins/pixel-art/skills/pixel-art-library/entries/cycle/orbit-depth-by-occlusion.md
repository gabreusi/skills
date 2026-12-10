---
id: cycle/orbit-depth-by-occlusion
type: rule
title: Show a small orbiting element's depth by hiding it behind the body on the back half
scope:
  kind: [effect, character, prop]
  view: any
  material: any
  motion: [loop, secondary]
  colors: [12, 25]
  size: [32, 70]
  not_for:
    - "large orbiters, which also need size change"
topic: [cycle, depth]
method: [frame-by-frame, procedural]
numbers:
  - v: "2x2 orbs, 16-frame orbit; one hidden in frames 4-12; no size change"
    basis: measured
evidence:
  - look: "orange 2x2 orbs cross in front of the robe, then one is gone behind it"
sources: [ref-124]
failure_modes:
  - "Drawn over the body all round, the orbit reads as flat circling."
---
Draw the orbiter over the body on the front pass and under it on the back pass; at this scale z-order alone carries depth.
