---
id: process/scene-plausibility-pass
type: rule
title: Before shipping a scene, walk it once for sense, element by element
scope:
  kind: [scene]
  view: any
  material: any
  colors: [80, 180]
  size: [213, 480]
  not_for:
    - "abstract or naive styles"
topic: [process, readability]
method: [index-buffer, procedural]
numbers:
  - v: "6 of 15 owner remarks on one scene were about sense, not pixels"
    basis: measured
evidence:
  - look: "every peak snow-capped; a level hat on a tilted face; trunks short of their crowns"
sources: [briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "A scene can pass every pixel check and still read as childish."
---
Ask of each element how it would be in the place: one snow line; a resting object follows what it rests on; parts connect; shadows lie away from the light; props share the scene's view; nothing tangent; repeats differ, yet stay one kind.
