---
id: perspective/one-eye-for-the-piece
type: rule
always: true
title: "Draw every thing from one eye; a thing lying on a surface is squashed as the surface is"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "UI and effects on the screen plane"
topic: [perspective, composition]
check: "Compare each lying thing's squash with a circle drawn on the ground around it; flag a mismatch."
numbers:
  - v: "a lying shape's squash equals the ground's at that depth, within 1 px"
    basis: target
evidence:
  - look: "failed: a starfish seen from straight above on a seabed seen at a low angle; a boulder seen from above in a side-view meadow"
sources: [briefs/2026-12-13-sea-hero-owner-review, briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "A thing in another view on purpose (a label, a map icon) needs a plate that takes it out of the space."
---
Fix where the eye is, then give every surface, prop and figure that view: a flat thing on the ground takes the ground's squash as a whole.
