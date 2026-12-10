---
id: fx/travel-by-streaks-subject-centered
type: rule
title: Show a fall or flight by redrawn streaks behind a subject that stays centered
scope:
  kind: [scene, effect]
  view: any
  material: any
  motion: [loop]
  colors: [11, 24]
  size: [67, 150]
  not_for:
    - "still images; travel across the frame"
topic: [fx, composition]
method: [frame-by-frame, procedural]
numbers:
  - v: "subject center within 4% of the frame"
    basis: measured
  - v: "1-2 px parallel streaks, 15-30% of their px redrawn per frame"
    basis: measured
evidence:
  - look: "vertical red 1-2 px streaks with kinks and gaps above the duck"
sources: [ref-037]
failure_modes:
  - "Streaks repeated every frame look frozen."
---
Hold the subject in place; draw streaks opposite its travel and re-seed them each frame.
