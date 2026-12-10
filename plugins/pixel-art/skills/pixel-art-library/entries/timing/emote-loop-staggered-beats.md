---
id: timing/emote-loop-staggered-beats
type: rule
title: In a short emote loop, lead with the lower body, follow with the head, hold the punchline longest
scope:
  kind: [character]
  view: [front]
  material: any
  motion: [idle, loop, emote]
  colors: [3, 6]
  size: [138, 309]
  not_for:
    - walk or run cycles
topic: [timing, spacing, cycle]
method: [frame-by-frame]
numbers:
  - v: "10 frames: 8 x 100 ms, face beat 200 ms, punchline 400 ms"
    basis: measured
  - v: "skirt f1-2, head dip f3-4, face f5-7; f1-2 reversed as f8-9"
    basis: measured
  - v: "stagger body and head 1+ frame; punchline hold 300+ ms"
    basis: guard
evidence:
  - look: "4 key poses: rest; skirt lifted; head lower with a wink; small heart beside the face"
sources: [ref-046]
failure_modes:
  - "Everything moving on the same frame reads stiff and symmetric."
---
Move the lower body first, start the head 2 frames later with a 1-2 px eased dip, hold the face beat, hold the emote longest, then replay the body frames backward.
