---
id: fx/screen-shake-one-frame
type: rule
title: Shake the whole scene once on contact - 4-6 px for one frame
scope:
  kind: [scene, effect]
  view: any
  material: any
  motion: [impact]
  colors: [8, 18]
  size: [171, 384]
  not_for:
    - "continuous motion such as rain"
topic: [fx, timing]
method: [frame-by-frame]
numbers:
  - v: "(-4,-4) offset on 1 frame of a 256 px canvas"
    basis: measured
  - v: "never shake more than 2 frames in a row"
    basis: guard
  - v: "heavy hit: (1,-6), then (-1,1) every other frame x6"
    basis: measured
evidence:
  - look: "contact frame: stretched figure, pale flash ellipse"
sources: [ref-100, ref-036]
conflicts:
  - "heavy hits add 1-px aftershocks on alternate frames"
failure_modes:
  - "Shaking every impact frame reads as jitter."
---
Offset the whole panel 4-6 px on the contact frame only, then snap back; a heavy hit may add 1-px aftershocks on alternate frames, integer offsets only.
