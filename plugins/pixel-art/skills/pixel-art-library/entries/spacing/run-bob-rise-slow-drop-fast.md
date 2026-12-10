---
id: spacing/run-bob-rise-slow-drop-fast
type: rule
title: Bob a run body first - rise 1 px per drawing, drop the whole bob at contact
scope:
  kind: [character]
  view: [side]
  material: any
  motion: [run]
  colors: [16, 36]
  size: [17, 37]
  not_for:
    - "12 px sprites: 1 px bob, 4 drawings"
topic: [spacing, cycle]
method: [frame-by-frame]
numbers:
  - v: "bob 3 px on 24 px, 2 bobs per 8 x 80 ms"
    basis: measured
  - v: "per half: up 1, 1, 1, then down 3 at contact"
    basis: measured
evidence:
  - look: "left: legs on a fixed body; middle: body bob only; right: full run"
sources: [ref-122]
failure_modes:
  - "Legs on a frozen body paddle in place."
conflicts:
  - "apex held 2 frames, slow fall: spacing/run-apex-hang"
---
Move torso and head as a block first: up 1 px per drawing, then the full drop on the contact drawing, twice per cycle; add legs after.
