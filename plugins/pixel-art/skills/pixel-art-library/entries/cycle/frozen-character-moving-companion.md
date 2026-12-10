---
id: cycle/frozen-character-moving-companion
type: rule
title: Freeze the character layer; animate only a prop or companion
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [idle, loop]
  colors: [14, 31]
  size: [35, 78]
  not_for:
    - "breathing idles"
topic: [cycle, detail-density]
method: [frame-by-frame]
numbers:
  - v: "frog px identical across keys; .02-.07 of canvas per frame"
    basis: measured
  - v: "hat and bird on twos (80 ms), water on ones"
    basis: measured
evidence:
  - look: "rest pose: the hat hides the frog's face, the bird sits folded"
  - look: "hat lifted and tilted by redrawing; frog and boat unchanged"
sources: [ref-022]
failure_modes:
  - "Moving the sleeper kills the contrast."
---
Keep the character fixed, move one prop or companion, and hide costly detail under the prop until the action reveals it.
