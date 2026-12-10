---
id: fx/landing-marks
type: rule
title: Mark a slam or landing with small detached light marks that spread and fade
scope:
  kind: [effect, character]
  view: [side, front]
  material: any
  motion: [jump, impact]
  colors: [8, 19]
  size: [13, 37]
  not_for:
    - "flight"
topic: [fx, timing]
method: [frame-by-frame]
numbers:
  - v: "white L-shaped marks 3-10 px from the feet, thinning over 3 frames"
    basis: measured
  - v: "1-3 px light neutral puffs at the feet, 2-4 frames"
    basis: target
evidence:
  - look: "white L marks clear of the body"
  - look: "pale 1-3 px puffs under the blob"
sources: [ref-112, ref-102]
failure_modes:
  - "Marks touching the body merge into it."
---
On landing, place a few light marks clear of the feet, spread them outward, drop them in 2-4 frames.
