---
id: fx/energy-shell-checker-flash
type: rule
title: Flash an energy shell for 2 frames as a 1-px checker of two attacker colors
scope:
  kind: [effect]
  view: any
  material: [energy]
  motion: [attack]
  colors: [8, 16]
  size: [23, 51]
  not_for:
    - "sprite shading: dither/no-tonal-checker-on-sprites"
topic: [fx, dither]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "disc 18 px (f34) to 34 px (f36); checker in f36-37 at 40 ms"
    basis: measured
  - v: "2 colors, both from the attacker"
    basis: measured
evidence:
  - look: "34-px disc: yellow rim, olive/yellow checker, solid highlight and crescent"
sources: [ref-036]
failure_modes:
  - "A long-held checker reads as texture, not glow."
---
Draw the shell's solid design, then for 1-2 frames fill its large areas with a 1-px checker of two attacker colors; keep rim, highlight and crescent solid.
