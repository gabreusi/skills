---
id: fx/spin-smear-bands
type: rule
title: Show a fast prop spin as 3-4 frames of flat smear bands wider than the figure
scope:
  kind: [character, item]
  view: any
  material: any
  motion: [attack, spin]
  colors: [9, 19]
  size: [17, 37]
  not_for:
    - "straight strikes: fx/smear-replaces-fastest-step"
topic: [fx, timing]
method: [frame-by-frame]
numbers:
  - v: "3-4 frames at 100 ms; band 28-34 px for a 19 px figure (1.2-1.7x)"
    basis: measured
  - v: "2-3 flat colors; one hue used only in smear frames"
    basis: measured
evidence:
  - look: "red, magenta, pale bands over the head"
sources: [ref-112]
failure_modes:
  - "Drawing the prop at every angle gives broken staircase lines."
---
Replace the hold at the top of a spin with flat bands sweeping the arc: the prop color, a lighter hue-shifted smear hue and the material's lightest tone as a streak.
