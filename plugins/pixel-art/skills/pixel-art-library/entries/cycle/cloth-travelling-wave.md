---
id: cycle/cloth-travelling-wave
type: rule
title: Wave an idle cape's hem with a sine shifted 1 px per frame, body frozen
scope:
  kind: [character]
  view: [side]
  material: [cloth]
  motion: [idle, secondary, loop]
  colors: [10, 22]
  size: [42, 93]
  not_for:
    - "running capes"
topic: [cycle, silhouette]
method: [procedural, frame-by-frame]
numbers:
  - v: "wavelength 33 px, crest to trough 12 px, 34 frames x 50 ms"
    basis: measured
  - v: "14-49 px change per frame, all cape"
    basis: measured
evidence:
  - look: "1-px sine, flat 4-5 px crests, 2:1 then 1:1 flanks"
sources: [ref-072]
failure_modes:
  - "Fractional shifts jitter."
---
Fill the cape down to a sine about one cape-width long; shift it 1 whole px per frame for wavelength frames; never redraw the body.
