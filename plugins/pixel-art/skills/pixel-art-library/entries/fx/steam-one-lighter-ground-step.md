---
id: fx/steam-one-lighter-ground-step
type: rule
title: Draw steam as one flat tone a step lighter than the ground, drifting up and reshaping
scope:
  kind: [effect]
  view: any
  material: [smoke]
  motion: [loop]
  colors: [12, 25]
  size: [67, 150]
  not_for:
    - "smoke puffs that break up (fx/smoke-lobe-lifecycle)"
topic: [fx, palette]
method: [procedural]
numbers:
  - v: "ground +.04 L, no outline, no gradient"
    basis: measured
  - v: "rises about 12 px/s at even speed, a wide band thinning to wisps"
    basis: measured
evidence:
  - look: "pale peach band on peach ground, no edge line"
  - look: "frame 54: band moved and split into thinner wisps"
sources: [ref-015]
failure_modes:
  - "Outlined or graded steam reads as a solid object."
---
Fill steam with the ground's next lighter step, unlined; shift it upward and reshape its edge each frame.
