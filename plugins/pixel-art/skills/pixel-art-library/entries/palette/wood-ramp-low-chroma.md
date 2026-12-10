---
id: palette/wood-ramp-low-chroma
type: rule
title: Ramp wood in about 7 low-chroma tones, lights orange, shadows to plum
scope:
  kind: [prop, tile, item]
  view: any
  material: [wood]
  colors: [8, 19]
  size: [32, 105]
  not_for:
    - painted or lacquered wood
topic: [palette, ramp]
method: [parametric-spec, hand-grid]
numbers:
  - v: "7 tones, L 0.09-0.50, steps 0.04-0.06 L; lights h 45-55, shadows h 0 to 330"
    basis: measured
  - v: "chroma <= 0.06"
    basis: guard
  - v: "stump: lit L .40-.66, h +30 to yellow; shadows L .32/.26, h 340/290"
    basis: measured
evidence:
  - look: "brown lights, plum and purple-black shadows, all greyish"
sources: [ref-148, ref-147]
failure_modes:
  - "Purples above 0.06 chroma turn the wood into plastic."
conflicts:
  - "Outline: darkest ramp step (ref-148) vs black (ref-147, lighter ramp)."
---
Build one shared wood ramp for all boards: lights near orange-brown, shadows rotating through plum to purple-black, chroma capped low; take the outline from its darkest step.
