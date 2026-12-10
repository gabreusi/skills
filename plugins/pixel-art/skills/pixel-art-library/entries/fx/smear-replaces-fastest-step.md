---
id: fx/smear-replaces-fastest-step
type: rule
title: Replace the fastest in-between with one smear frame
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  motion: [attack, impact]
  colors: [6, 18]
  size: [19, 63]
  not_for:
    - "cyclic sways"
topic: [fx, spacing, timing]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "step over 1/3 of sprite width: exactly 1 smear frame"
    basis: target
  - v: "37 px long, 4 thick; fall: 37 px for a 14 px body"
    basis: measured
evidence:
  - look: "one cream smear band with a black edge spans the whole thrust"
  - look: "1-2 px streaks in body reds"
sources: [ref-081, ref-100]
failure_modes:
  - "In-betweens soften it."
conflicts:
  - "hue: easing new light tone; impacct body ramp"
---
When one step exceeds a third of the sprite, draw one flat smear frame spanning both poses, then cut to contact or squash.
