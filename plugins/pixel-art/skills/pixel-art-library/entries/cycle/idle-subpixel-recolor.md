---
id: cycle/idle-subpixel-recolor
type: rule
title: Animate an idle by recoloring rim and highlight pixels inside a fixed box
scope:
  kind: [creature, character]
  view: any
  material: any
  motion: [idle, sub-pixel]
  colors: [6, 24]
  size: [21, 78]
  not_for:
    - "8 px sprites (ramps too short)"
topic: [cycle, shading]
method: [subpixel-recolor, frame-by-frame]
numbers:
  - v: "18 to 38 of 386 px change per step (5-10%); box and bob 0"
    basis: measured
  - v: "figure: 10-80 of 956 px per frame"
    basis: measured
evidence:
  - look: "vs orange-f0: same outline, orange band 1 row up"
  - look: "#0 vs #8: same box, eyes 1 px up"
sources: [ref-074, ref-134]
failure_modes:
  - "Moving the box 1 px on a small blob reads as a hop."
conflicts:
  - "lights and embers: fx/color-only-flicker"
  - "limbed idles: also cycle/idle-two-pose-bob"
---
Keep the box still; shift shade bands and highlight rows by recoloring 1-10% of pixels per step.
