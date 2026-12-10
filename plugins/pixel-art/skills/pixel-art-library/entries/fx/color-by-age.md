---
id: fx/color-by-age
type: rule
title: "Color particles and trails by age: newest white, oldest darkest"
scope:
  kind: [effect]
  view: any
  material: [emissive]
  motion: [impact, attack]
  colors: [8, 19]
  size: [8, 49]
  not_for:
    - "smoke, which has no age ramp"
topic: [fx, ramp]
light: [emissive]
method: [procedural, palette-animation]
numbers:
  - v: "white plus 4 warm steps 0.10 L apart; red under 10% of effect px"
    basis: measured
  - v: "smear trail: head white, body one step down, tail two steps"
    basis: measured
evidence:
  - look: "comet: white head, orange body, red and orange specks lagging"
  - look: "stretched ghost: pale head, mid body, dark blue tail"
sources: [ref-103, ref-108]
failure_modes:
  - "One color for all ages hides the direction."
---
Give each particle or trail segment a ramp step by age: newborn white, one step darker per beat, the darkest only just before it vanishes.
