---
id: cycle/rigid-plates-move-speculars
type: rule
title: Animate armor by shifting whole plates and redrawing only their speculars each frame
scope:
  kind: [character, prop]
  view: any
  material: [metal]
  motion: [idle]
  colors: [8, 14]
  size: [16, 64]
  not_for:
    - cloth, hair or flesh parts, which deform
topic: [cycle, light]
method: [frame-by-frame]
numbers:
  - v: "8 drawings x 100 ms; top bobs 3 px, feet 0; plates shift 1-3 px"
    basis: measured
evidence:
  - look: "rest frame: pale speculars on the rounded shoulder plates"
  - look: "same outlines lower, pauldron highlights reshaped"
sources: [ref-105]
failure_modes:
  - "Highlights fixed while plates move look painted on."
---
Keep each plate's outline intact and move it whole through the loop, feet planted; re-place and reshape the specular clusters every frame so light seems to slide over the metal.
