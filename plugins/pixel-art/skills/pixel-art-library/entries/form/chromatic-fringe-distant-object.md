---
id: form/chromatic-fringe-distant-object
type: rule
title: Make a 3-6 px distant glowing object read as a tilted disc with a fixed-order color fringe
scope:
  kind: [effect, scene]
  view: any
  material: [emissive]
  colors: [33, 73]
  size: [3, 6]
  not_for:
    - "stars, arcs and anything lit from outside"
topic: [form, detail-density]
light: [emissive]
method: [stamp-cluster, procedural]
numbers:
  - v: "2-4 px white/yellow dash; 1 green px left per row, 1 maroon px right"
    basis: measured
  - v: "green has white to its right in 170 of 238 pixels, to its left in 4"
    basis: measured
evidence:
  - look: "distant dashes: white and yellow cores with blue and green fringe pixels"
sources: [ref-054]
failure_modes:
  - "A random fringe direction per object reads as noise."
---
Keep the same fringe order on every instance in the scene, and vary only dash length and angle.
