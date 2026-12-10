---
id: texture/snow-cap-overhang
type: rule
title: Cap up-facing surfaces with snow that overhangs 1 px over a 1-px dark line
scope:
  kind: [prop, scene, tile]
  view: any
  material: [snow, ice]
  colors: [8, 16]
  size: [24, 184]
  not_for:
    - vertical faces; snow only where the surface faces up
topic: [texture, form]
method: [parametric-spec, procedural]
numbers:
  - v: "pale-grey blobs on about 35% of the cap (119 of 314 px)"
    basis: measured
  - v: "normal-y threshold 0.6 is a default, not from the source"
    basis: target
evidence:
  - look: "white cap, pale-grey patches, stair edge, overhang drips over the teal ice"
sources: [ref-098]
failure_modes:
  - "Snow on vertical faces flattens the form."
---
Paint snow where the normal points up, push it 1 px past the edge, run 1 px of the darkest local color under it, and shade it with pale-grey blobs.
