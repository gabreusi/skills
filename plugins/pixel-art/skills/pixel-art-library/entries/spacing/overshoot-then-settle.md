---
id: spacing/overshoot-then-settle
type: rule
title: End a strong move 1-4 px past its target for a frame, then settle and hold
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  motion: [attack, hit, impact]
  colors: [6, 18]
  size: [19, 63]
  not_for:
    - "calm or slow moves: ease out only"
topic: [spacing, timing]
method: [frame-by-frame]
numbers:
  - v: "pass the target by 2-4 px (2-5% of travel), settle next frame, hold 4 frames"
    basis: measured
  - v: "landing: body 1 px below rest for 1 frame"
    basis: measured
  - v: "chop: blade below the rest line for 4 frames"
    basis: measured
evidence:
  - look: "#6 extended, #7 settle, #8 held"
sources: [ref-081, ref-096, ref-100]
failure_modes:
  - "Overshoot everywhere wobbles."
---
Carry a strong or fast move 1-4 px past its end pose for one frame, settle onto the pose, then hold it.
