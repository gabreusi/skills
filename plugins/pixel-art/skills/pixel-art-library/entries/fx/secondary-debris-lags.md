---
id: fx/secondary-debris-lags
type: rule
title: "Let light secondary debris fly slower and land later than the main pieces"
scope:
  kind: [prop, effect]
  view: any
  material: any
  motion: [impact]
  colors: [6, 25]
  size: [12, 66]
  not_for:
    - "single-material breaks"
topic: [fx, spacing]
method: [procedural, frame-by-frame]
numbers:
  - v: "petals at about half the shard speed, landing 0.5-1 s later"
    basis: measured
  - v: "debris still moving 2 frames after the fire ends"
    basis: measured
evidence:
  - look: "shards settled on the floor while three red petals still float 4-20 px up"
sources: [ref-070, ref-083]
failure_modes:
  - "Everything landing together reads as one rigid mass."
---
Give petals, sparks or dust their own slower fall so they keep moving after the main pieces and the effect have stopped.
