---
id: texture/boulder-crevice-fill
type: rule
title: Fill rock tiles with 5-6 cap-lit boulders in a connected crevice network of the darkest steps
scope:
  kind: [tile]
  view: any
  material: [stone, ground]
  colors: [8, 16]
  size: [16, 32]
  not_for:
    - single props, where cluster noise reads as dirt
topic: [texture, tiling]
light: [key-top]
method: [procedural, stamp-cluster]
numbers:
  - v: "5-6 stones of 6-12 px per 24x24 tile, 1-3 px light cap"
    basis: measured
  - v: "crevice orphans about 30 per 1000 px"
    basis: measured
evidence:
  - look: "light-topped ovals; dark crevices with specks and violet accents"
sources: [ref-104]
failure_modes:
  - "Orphans over 40 per 1000 px or outside crevices read as static."
---
Shade each stone from the top with a small light cap, ramp down to the crevice; keep the crevices connected, in the two darkest steps, with sparse single-pixel specks and one cool accent.
