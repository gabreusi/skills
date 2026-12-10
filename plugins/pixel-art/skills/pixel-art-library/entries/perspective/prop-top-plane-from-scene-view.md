---
id: perspective/prop-top-plane-from-scene-view
type: rule
title: Take a prop's visible top plane from the scene's eye level, not from its construction's default view
scope:
  kind: [scene, prop]
  view: [side]
  material: any
  colors: [80, 180]
  size: [14, 75]
  not_for:
    - "isometric and top-down pieces"
topic: [perspective, form]
method: [parametric-spec, index-buffer]
numbers:
  - v: "top plane 0.24 of the width (half the rock's height) read as isometric; 0.07-0.09 accepted"
    basis: measured
evidence:
  - look: "failed: 50 px boulder, top plane half its height, base dipping forward, in a side-view meadow"
sources: [briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "A prop seen from above in a side-view scene reads as pasted in."
---
In a scene with a horizon, show of a prop's top only what the eye level allows (a sliver near the horizon's height), keep its base level, and draw every prop of the scene in that one view.
