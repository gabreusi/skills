---
id: timing/hit-stop-flat-silhouette
type: rule
title: Freeze the biggest hit as 1-2 frames of a flat light silhouette on a dark band
scope:
  kind: [character, creature, effect]
  view: any
  material: any
  motion: [hit, impact]
  colors: [8, 18]
  size: [24, 63]
  not_for:
    - "every hit: at most one per sequence"
topic: [timing, readability]
method: [frame-by-frame]
numbers:
  - v: "hold 2 frames (160 ms) before contact"
    basis: measured
  - v: "small enemy: 1 contrast frame (light or black) before the burst"
    basis: measured
evidence:
  - look: "batter flat pale gray on a near-black band"
  - look: "pale spiked burst around a small eye"
sources: [ref-100, ref-096]
failure_modes:
  - "Freezing every hit removes the emphasis."
---
On the one hit that matters, hold 1-2 frames of the subject as one light flat value on a near-black band, then burst.
