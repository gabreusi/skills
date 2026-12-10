---
id: fx/smoke-lobe-lifecycle
type: rule
title: Break a smoke puff up lobe by lobe through crescent, arc and fragments
scope:
  kind: [effect]
  view: any
  material: [smoke]
  colors: [8, 16]
  size: [16, 34]
  motion: [impact]
  not_for:
    - leaf or debris bursts, which fall
topic: [fx, spacing]
method: [frame-by-frame, procedural]
numbers:
  - v: "3-6 lobes; each shrinks 20-60% per frame (41, 29, 21, 20, 16, 6 px)"
    basis: measured
  - v: "at most 2 pieces per lobe, none under 2 px; under 5% of peak area by frame 9"
    basis: target
evidence:
  - look: "crescent, open arc, then 2-px fragments"
sources: [ref-129]
failure_modes:
  - "Random pixel erosion makes noise; lobes dying together look like a shrink."
---
Animate each lobe alone: brief growth, a shrinking crescent, an arc, two fragments, gone. Stagger deaths by a frame and erode the bottom first.
