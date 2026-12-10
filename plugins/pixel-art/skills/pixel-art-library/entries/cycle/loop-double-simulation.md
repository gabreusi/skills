---
id: cycle/loop-double-simulation
type: rule
title: Close an effect loop by simulating two periods and keeping the second
scope:
  kind: [effect]
  view: any
  material: any
  colors: [8, 25]
  size: [8, 70]
  motion: [loop]
  not_for:
    - one-shot effects such as impacts
topic: [cycle, timing]
method: [procedural, frame-by-frame]
numbers:
  - v: "residual between frame N and N plus the period under 5% (0.037 here)"
    basis: target
  - v: "seam change 4.3% vs 4.0-9.1% for other steps"
    basis: measured
evidence:
  - look: "waves alive at every stage, none starting together"
  - look: "graph: flame lives wrap the seam"
sources: [ref-085, ref-124]
failure_modes:
  - "Waves pop in or vanish at the seam."
---
Run the effect for two loop lengths and keep the second, so elements alive at the end carry into frame 1; diff frame N against N plus the period.
