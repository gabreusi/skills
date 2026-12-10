---
id: fx/spin-peak-frame-hatch
type: rule
title: On the fastest frames of a spin, hatch the light-shadow boundary with the transition tone
scope:
  kind: [creature, prop, item]
  view: any
  material: any
  motion: [loop, spin]
  colors: [11, 24]
  size: [36, 79]
  not_for:
    - "rest and slow frames, which stay clean planes"
topic: [fx, dither]
method: [frame-by-frame]
numbers:
  - v: "only on frames 8-13 of 16, where change is .45-.51"
    basis: measured
  - v: "1-px diagonal stripes 2 px apart, or a 1-px checker band"
    basis: measured
evidence:
  - look: "underside: light and mid orange in diagonal 1-px stripes"
sources: [ref-037]
failure_modes:
  - "Hatching on rest frames reads as texture."
---
Add a 1-px hatch or checker of the transition tone across the terminator on the 2-4 fastest frames only.
