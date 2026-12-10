---
id: palette/sky-flat-bands
type: rule
title: Quantize a scene sky into 3-6 flat bands with broken seams
scope:
  kind: [scene]
  view: any
  material: [sky]
  colors: [11, 37]
  size: [86, 682]
  not_for:
    - deep skies graded by dots (dither/ordered-depth-gradient)
topic: [palette, composition]
light: [dusk, diffuse]
method: [parametric-spec, procedural]
numbers:
  - v: "3-6 bands 0.02-0.05 L apart; 0.06-0.12 L on a warm dusk ramp"
    basis: measured
  - v: "seams: runs of 3-15 px with 1-2 px jitter; no straight run over 40 px"
    basis: measured
evidence:
  - look: "ragged seam under the red band"
sources: [ref-042, ref-014, ref-033, ref-064]
failure_modes:
  - "Smooth gradients read as digital."
conflicts:
  - "ref-033, ref-064: straight diagonal seams stepping 3:1-5:2"
---
Band the sky flat, lightest toward the sun or horizon, and break each seam into cloud-like ragged runs.
