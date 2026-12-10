---
id: process/overdraw-under-moving-parts
type: rule
title: Paint under cut-out parts and hide pivots behind a band
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  motion: [idle]
  colors: [11, 24]
  size: [76, 171]
  not_for:
    - "single rigid parts"
topic: [process]
method: [modular-cutout]
numbers:
  - v: "darkest step, past the part's travel (4 px)"
    basis: measured
  - v: "joint band 2-4 px wide, hue unlike the limbs"
    basis: target
evidence:
  - look: "headless chest: dark fill where the skull sits"
  - look: "arm in a shoulder shell; red elbow strap"
sources: [ref-107]
failure_modes:
  - "Gaps open at pivots when parts move."
---
Fill what a moving part can uncover with the darkest step; end parts under a sleeve, strap or shell.
