---
id: perspective/oblique-front-elevation
type: rule
title: Draw oblique blocks as flat front elevations with depth on 1:1 diagonals only
scope:
  kind: [scene, tile, prop]
  view: [oblique]
  material: any
  colors: [30, 65]
  size: [158, 354]
  not_for:
    - true isometric art (2:1 runs on both axes)
topic: [perspective, form]
method: [vector-raster, procedural]
numbers:
  - v: "receding edges 1:1 only; terrain faces 2-3 colors each"
    basis: measured
evidence:
  - look: "fence fronts face the viewer flat; sand edges step 1:1"
sources: [ref-029]
failure_modes:
  - "Mixing 1:1 and 2:1 depth edges breaks the projection; lint terrain slopes."
---
Draw every front face unforeshortened and every receding edge as a clean 1:1 stair, one slope for all depth edges in the scene.
