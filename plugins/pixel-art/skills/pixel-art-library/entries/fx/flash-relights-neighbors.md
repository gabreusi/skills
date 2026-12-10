---
id: fx/flash-relights-neighbors
type: rule
title: "Relight nearby surfaces only on the flash frame"
scope:
  kind: [effect, vehicle, character]
  view: any
  material: any
  motion: [impact, attack, loop]
  colors: [8, 39]
  size: [10, 94]
  not_for:
    - "steady lights (light/point-light-spill)"
topic: [fx, light]
light: [emissive]
method: [frame-by-frame, palette-animation]
numbers:
  - v: "hull: 20 of 1,000 px within 4 px of the nozzle"
    basis: measured
  - v: "muzzle: stage one step darker, shooter rim lighter"
    basis: measured
evidence:
  - look: "white flame; cyan-white hull edge at the nozzle"
sources: [ref-116, ref-071]
failure_modes:
  - "A lasting relight reads as a recolor."
---
On the flash frame lighten the few pixels facing the effect by 1-2 steps, optionally darken the stage; restore both next frame.
