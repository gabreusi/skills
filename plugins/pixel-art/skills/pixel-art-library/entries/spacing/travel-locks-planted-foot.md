---
id: spacing/travel-locks-planted-foot
type: anti-pattern
title: Match ground speed to the stride so the planted foot never slides
scope:
  kind: [character, creature]
  view: [side]
  material: any
  motion: [run, walk]
  colors: [16, 36]
  size: [17, 37]
  not_for:
    - "in-place cycles with a scrolling ground"
topic: [spacing]
method: [frame-by-frame]
check: "During contact drawings the planted foot's world x moves at most 1 px."
numbers:
  - v: "44 px per 640 ms cycle for a 25 px runner"
    basis: measured
  - v: "step 0-8 px per drawing, bunched on push-off"
    basis: measured
evidence:
  - look: "slow X runner gains about 9 px per cycle and skates; check runner covers about 44"
sources: [ref-122]
failure_modes:
  - "Constant slow travel makes feet skate."
---
Move the sprite only while no foot is planted, by the distance the stride covers; a planted foot keeps its world x.
