---
id: spacing/arc-apex-hang
type: rule
title: Ease a jump or bounce arc - steps shrink into the apex, hold it, then accelerate down
scope:
  kind: [character, creature, prop]
  view: [side]
  material: any
  motion: [jump, impact]
  colors: [5, 18]
  size: [13, 36]
  not_for:
    - "run bob: spacing/run-apex-hang"
topic: [spacing]
method: [frame-by-frame, procedural]
numbers:
  - v: "rise 8, 6, 5 px, apex held 2 frames, fall 5, 5, 8 px"
    basis: measured
  - v: "x step 6-8 px near apex, 12-14 into the landing"
    basis: measured
  - v: "bounce: step near apex at most 1/4 of the largest (3 vs 24 px)"
    basis: measured
evidence:
  - look: "yellow top line: three rising steps, a 2-frame plateau, steps growing down"
sources: [ref-102, ref-132]
failure_modes:
  - "Even spacing on the arc reads as a sliding sprite."
---
Shrink vertical steps into the apex, hold it 2-4 frames, then grow them into the landing; slow the horizontal step near the apex too.
