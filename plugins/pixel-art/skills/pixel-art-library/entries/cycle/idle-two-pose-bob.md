---
id: cycle/idle-two-pose-bob
type: rule
title: Build an idle from down and up poses 1 px apart, feet fixed
scope:
  kind: [character, creature]
  view: [front, three-quarter, side]
  material: any
  motion: [idle]
  colors: [10, 73]
  size: [21, 60]
  not_for:
    - "fliers; figures over 60 px (2 px bob)"
topic: [cycle, spacing]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "up pose: rows above the hips 1 px up, width 27 to 25"
    basis: measured
  - v: "bob about 1 px per 30 px of height"
    basis: measured
  - v: "toad: head 1 px down, throat +38%, 200 ms a pose"
    basis: measured
evidence:
  - look: "vs girl2-f0: face 1 row up, legs straight"
  - look: "down pose: throat swollen; feet fixed"
sources: [ref-074, ref-060, ref-149]
failure_modes:
  - "A whole-sprite shift reads as hopping."
---
Copy the down pose's upper body 1 px up for the up pose, redraw arms and legs narrower (or swell a throat); feet never move.
