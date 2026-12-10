---
id: shading/blob-cap-top-row
type: rule
title: Light each small leaf or flower blob with a cap on its top row
scope:
  kind: [scene]
  view: any
  material: [foliage, flower]
  colors: [16, 34]
  size: [36, 81]
  not_for:
    - big canopy masses (light the lobes first)
topic: [shading, cluster]
light: [diffuse, key-top]
method: [stamp-cluster, procedural]
numbers:
  - v: "cap 2-4 px wide on the top row, one mid-light row, mid body, dark gaps; cap hue +15 to +30 deg"
    basis: measured
evidence:
  - look: "pale caps on mid-blue blobs, navy gaps"
sources: [ref-033]
failure_modes:
  - "Cap pixels with no body under them become sparkle noise."
---
Give each blob a light cap on its top row over one mid-light row, a mid body, and dark gaps between blobs. Every cap pixel sits on body color.
