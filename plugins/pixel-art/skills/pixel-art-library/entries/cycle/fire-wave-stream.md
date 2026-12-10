---
id: cycle/fire-wave-stream
type: rule
title: Animate fire as staggered crescent waves that rise, thin and detach
scope:
  kind: [effect]
  view: any
  material: [fire]
  colors: [8, 11]
  size: [8, 64]
  motion: [loop]
  not_for:
    - embers, which flicker in place
topic: [cycle, fx, timing]
light: [emissive]
method: [frame-by-frame, procedural]
numbers:
  - v: "wave 3-6 px thick, 1-px tip, rises over 3-5 drawings; a new wave every 2-3 drawings"
    basis: measured
  - v: "6 drawings at 100 ms; base area within 10% while its top moves 4-6 px"
    basis: measured
evidence:
  - look: "green-marked wave rises and detaches, frames 0-5"
sources: [ref-085]
failure_modes:
  - "Noise flicker scatters orphans; mirrored waves look fake."
---
Spawn each wave at the base, raise and narrow it, detach it, let it die; start the next before the last dies. The base mass stays steady, only its top edge moves.
