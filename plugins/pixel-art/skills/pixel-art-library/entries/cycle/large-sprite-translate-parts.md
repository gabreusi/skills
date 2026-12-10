---
id: cycle/large-sprite-translate-parts
type: rule
title: Idle a large figure by moving rigid parts whole on staggered frames; redraw only small parts
scope:
  kind: [character, creature]
  view: [front]
  material: any
  motion: [idle]
  colors: [11, 66]
  size: [76, 294]
  not_for:
    - "sprites under about 64 px: draw frame by frame"
topic: [cycle, process]
method: [modular-cutout, frame-by-frame]
numbers:
  - v: "7 parts; 8 x 120 ms; offsets 1-4 px"
    basis: measured
  - v: "head -2, shoulder -1, torso -1 px; torso starts 1 frame late, settles first; 12 x 180 ms"
    basis: measured
evidence:
  - look: "parts outlined 1 px black; 1-px pupils"
  - look: "unoutlined head 1 px up vs f0"
sources: [ref-107, ref-023]
conflicts:
  - "unoutlined figure: touch up seams by hand"
failure_modes:
  - "Rotating parts doubles outlines; all-rigid loops look mechanical."
---
Cut the body into closed parts, translate them by whole pixels with offset phases, and redraw only small expressive parts each frame.
