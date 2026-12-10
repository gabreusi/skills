---
id: cycle/sub-loops-divide-file-length
type: rule
title: Layer an idle or a crowd as sub-loops whose lengths divide the file length, out of phase
scope:
  kind: [character, creature, prop, scene]
  view: any
  material: any
  motion: [idle, loop, secondary]
  colors: [12, 51]
  size: [12, 70]
  not_for:
    - one-shot actions
topic: [cycle, timing]
method: [frame-by-frame, procedural]
numbers:
  - v: "N=16 x 100 ms; layers 8, 16, 16, 5 padded to 16"
    basis: measured
  - v: "room props on a 140 ms tick: 280, 700, 1400, 2800 ms in 5600"
    basis: measured
evidence:
  - look: "rows of 8, 16, 16, 5 cells, keys offset"
  - look: "each sprite at its own bob and pose"
sources: [ref-124, ref-016, ref-106]
failure_modes:
  - "Coprime lengths bloat the file; equal offsets pulse together."
---
Frame f uses layer frame (f + offset) mod L; make each L divide N or pad it; give each layer or actor its own offset or length; keep the body calmer than the effects.
