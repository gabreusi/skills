---
id: texture/checker-as-mesh-material
type: rule
title: Use an even checker of two close steps as a mesh or sheer-fabric texture, inside the outline
scope:
  kind: [character, prop]
  view: any
  material: [cloth, plastic]
  colors: [16, 163]
  size: [10, 90]
  not_for:
    - "gradients or shading"
topic: [texture, dither]
method: [procedural, parametric-spec]
numbers:
  - v: "steps 0.03-0.05 L apart on tights"
    basis: measured
  - v: "checker share 0.01-0.03 of the canvas"
    basis: target
evidence:
  - look: "legs a fine mauve checker inside the plum outline"
  - look: "rows 148-162: round sponge in a lavender/violet checker, navy outline"
sources: [ref-005, ref-006]
failure_modes:
  - "Checker used for shading too blurs the material read."
---
Fill a mesh or sheer material with a 1-px checker of two adjacent steps, clipped to its outline; use no checker for gradients.
