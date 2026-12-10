---
id: timing/trap-tell-then-one-frame-strike
type: rule
title: Time a trap as rest, partial-reveal tell, one-frame strike, settle, eased retract
scope:
  kind: [prop]
  view: [side]
  material: any
  motion: [attack, loop]
  colors: [14, 30]
  size: [24, 60]
  not_for:
    - "decorative props with no cycle"
topic: [timing, spacing]
method: [frame-by-frame]
numbers:
  - v: "spikes: rest 400, tell 400 ms at 7 of 24 px, strike 1 frame, retract 4 steps"
    basis: measured
  - v: "crusher: 2 px pull-back, 16 px slam in 1 frame, overshoot 5 px; 80 ms tick"
    basis: measured
evidence:
  - look: "crusher block a full slam right of its rest place, red eye lit"
sources: [ref-095]
failure_modes:
  - "Eased strikes feel soft; the strike must be one frame."
---
Show about 30% of the trap for 240-400 ms as a tell, jump to full extent in one frame, settle 1-2 px, and retract over 3-4 eased frames.
