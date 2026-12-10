---
id: detail-density/eye-size-by-figure-height
type: rule
title: Size eyes by figure height - none or a 2-px band under 12 px, 1-2 px bars to about 25 px
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [10, 42]
  size: [6, 102]
  not_for:
    - busts over 100 px
topic: [detail-density, readability]
method: [hand-grid]
numbers:
  - v: "8-10 px: 2x2 skin face, no eyes, or a 2-px eye band of C > 0.15"
    basis: measured
  - v: "17 / 21 / 26 px tall: eyes 1x1 / 2x1 / 2x2 or disc plus pupil"
    basis: measured
  - v: "15x17 chibi: 1x2 bars 4 px apart; 68-px bust: 4x3 eye, 1 catchlight"
    basis: measured
evidence:
  - look: "eyes grow from 1 to 2 px over three stages"
sources: [ref-039, ref-057, ref-056]
failure_modes:
  - "Two 1-px eyes in a 3-px face read as blur."
---
Pick the eye size from figure height, place it after the silhouette, in the darkest feature color; under 12 px use one 2-px band or none.
