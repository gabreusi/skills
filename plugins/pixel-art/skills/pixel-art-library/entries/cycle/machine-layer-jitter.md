---
id: cycle/machine-layer-jitter
type: rule
title: Run a machine as layers jittering 0-1 px plus pistons on irregular strokes
scope:
  kind: [prop, vehicle]
  view: any
  material: [metal]
  motion: [loop]
  colors: [11, 24]
  size: [65, 145]
  not_for:
    - "organic idles"
topic: [cycle, timing]
method: [modular-cutout, procedural]
numbers:
  - v: "side cover 1 px down and up every frame, 240 ms period"
    basis: measured
  - v: "piston strokes about 8 frames, pauses vary; no clean period"
    basis: measured
evidence:
  - look: "outlined steel box with side cover, red lens and a two-rod piston clamp"
sources: [ref-107]
failure_modes:
  - "Equal strokes on a short loop look canned."
---
Shift independent layers 0 or 1 px on alternate frames and give big parts stroke lengths and pauses that vary, so the whole never repeats exactly.
