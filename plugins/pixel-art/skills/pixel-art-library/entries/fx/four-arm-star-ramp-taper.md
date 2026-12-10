---
id: fx/four-arm-star-ramp-taper
type: rule
title: Draw a big star as a white core inside nested ramp diamonds whose arms taper to 1-px lines
scope:
  kind: [effect, scene]
  view: any
  material: [emissive]
  colors: [4, 7]
  size: [57, 128]
  not_for:
    - "1-5 px background stars"
topic: [fx, light]
light: [emissive, night]
method: [parametric-spec, hand-grid]
numbers:
  - v: "4 steps: deep blue h 252, blues, cyan h 202, white core about 10 px"
    basis: measured
  - v: "arms taper 1 px per ramp step; tips end as 1-px lines"
    basis: measured
evidence:
  - look: "white rounded diamond, cyan then blues out along 4 long arms and 4 short diagonals, 1-px tips"
sources: [ref-130]
failure_modes:
  - "A dithered halo instead of steps blurs the star."
---
Make glow by color steps, not dither: each ramp step is a shrinking star shape inside the last, the arms stepping in 1 px per tone.
