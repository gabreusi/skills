---
id: fx/thin-smoke-translucent-curl
type: rule
title: Rise thin smoke as a 1-2 px S-curve, blended half over the background, reshaped every pose
scope:
  kind: [effect]
  view: any
  material: [smoke]
  motion: [loop, secondary]
  colors: [56, 124]
  size: [144, 324]
  not_for:
    - "tight palettes with no blend colors"
topic: [fx, cycle]
method: [frame-by-frame, procedural]
conflicts:
  - "fx/steam-one-lighter-ground-step draws steam as one opaque tone (12-25 colors)"
numbers:
  - v: "cool lavender at 40-60% opacity"
    basis: measured
  - v: "2-frame holds at 70 ms (140 ms per pose)"
    basis: measured
evidence:
  - look: "8 frames: a thin grey-lavender S curl over red rock, its bends shifting each frame"
sources: [ref-034]
failure_modes:
  - "An opaque wide plume hides the subject."
---
Draw the wisp as one thin S-curve rising from the source, blend it with what lies behind, and move its bends to a new place each pose.
