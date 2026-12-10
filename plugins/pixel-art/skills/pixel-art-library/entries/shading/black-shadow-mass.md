---
id: shading/black-shadow-mass
type: rule
title: In low-key figures, let pure black be outline, deep shadow and cast shadow in one mass
scope:
  style: [anime]
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 24]
  size: [64, 200]
  not_for:
    - sprites near 32 px (cap black near 25%); daylight scenes
topic: [shading, outline, silhouette]
light: [key-top-left, low-light]
method: [vector-raster, paint-downscale]
numbers:
  - v: "black 20-30% of opaque px (orc), >= 40% (bust on black)"
    basis: target
evidence:
  - look: "lumps fall off into one black mass"
  - look: "jaw shadow merges with the ground"
sources: [ref-041, ref-017]
failure_modes:
  - "Over 35% black, or black between lit areas, makes a blob."
conflicts:
  - "shared-dark-not-black: no #000000 at 9-39 colors."
---
Snap every region beyond the core shadow to black, merged with the outline and cast shadow; no line where two lit colors meet; lit edges take a dark local tone or none.
