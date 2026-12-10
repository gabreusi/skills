---
id: timing/ambient-twos-action-ones
type: rule
title: In a fight scene, run ambient loops on twos and the action on ones, then settle on long holds
scope:
  kind: [scene, character]
  view: any
  material: any
  motion: [attack, hit, loop]
  colors: [8, 16]
  size: [171, 384]
  not_for:
    - cinematic wind-ups (timing/prep-on-twos-strike-on-ones)
topic: [timing]
method: [frame-by-frame]
numbers:
  - v: "40 ms action frames (44), 80 ms ambient frames (54)"
    basis: measured
  - v: "post-impact settle 120-200 ms: 3-5 video frames"
    basis: measured
evidence:
  - look: "after the hit: hero lands crouched, walks back, spreads arms, idles while the block cycles back"
sources: [ref-036]
failure_modes:
  - "One frame rate for everything flattens the hit into the idle."
---
Keep walkers and prop cycles on 2-frame holds while attacks and effects change every frame; after the impact, hold 3-5 frames before ambient timing resumes.
