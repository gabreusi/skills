---
id: depth/background-props-one-tone-on-dark
type: rule
title: On a dark ground, draw background props in 1-2 tones just above it, unlined
scope:
  kind: [scene]
  view: any
  material: any
  colors: [4, 18]
  size: [39, 330]
  not_for:
    - day scenes
topic: [depth, palette, readability]
light: [low-light, night]
method: [parametric-spec, index-buffer]
numbers:
  - v: "wall 1 color .06 L above an L .20 ground"
    basis: measured
  - v: "back planets 2 tones within .05 L"
    basis: measured
  - v: "posters in the 2 darkest neutrals, .1 L apart"
    basis: measured
evidence:
  - look: "dull plum wall blocks one step above near-black, behind a pale rabbit"
  - look: "slate posters (#262b33) barely lighter than the near-black wall (#14120e)"
sources: [ref-080, ref-130, ref-007]
failure_modes:
  - "Outlined back planes steal the focus."
---
Keep back-plane objects to 1-2 colors a step above the ground; outlines and contrast stay in front.
