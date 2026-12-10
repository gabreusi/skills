---
id: timing/attack-anticipate-strike-recover
type: rule
title: Time a melee attack as wind-up, peak-change contact, decaying settle, overshoot to rest
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [attack, impact]
  colors: [8, 25]
  size: [26, 63]
  not_for:
    - "16 px bites: 1/1/2 frames"
topic: [timing, spacing]
method: [frame-by-frame]
numbers:
  - v: "9 drawings, 3 wind-up / 3 slash / 3 recovery"
    basis: measured
  - v: "changed px 109, 417, 1304, 1103, 366, 478, 303, 567"
    basis: measured
  - v: "chop: 3 back (40-45% of size), 1 smear, 4 overshoot, 3 recover"
    basis: measured
  - v: "ready 200-250 ms, contact 40-60, recovery 60-80"
    basis: target
evidence:
  - look: "3 contact, 6-8 new path, 8 overshoot"
sources: [ref-136, ref-100]
failure_modes:
  - "A recovery replaying the slash looks rewound."
---
Wind up 1-2 frames, put the biggest change on contact, let it decay, then return by a new path and overshoot rest by 1-2 px.
