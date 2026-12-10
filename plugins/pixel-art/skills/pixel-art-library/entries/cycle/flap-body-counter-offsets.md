---
id: cycle/flap-body-counter-offsets
type: rule
title: Hover a flyer by sinking the body as wings rise and snapping it up on the downstroke
scope:
  kind: [creature]
  view: [front]
  material: any
  motion: [loop]
  colors: [6, 12]
  size: [25, 55]
  not_for:
    - "16 px flyers: offsets about 1,0,1,-2,0,1,-1"
topic: [cycle, spacing]
method: [frame-by-frame]
numbers:
  - v: "body dy +1,+1,+1,-3,-1,+1,0 over 7 x 80 ms; sum 0"
    basis: measured
  - v: "wings-down box width 19 of 37 px open"
    basis: measured
evidence:
  - look: "#0-2 wings open and up, #3-4 wrapped down and narrow, #5-6 reopen"
sources: [ref-146]
failure_modes:
  - "Offsets not summing to 0 drift; equal rise and fall look mechanical."
---
Keep holds equal and put speed in the offsets: sink 1 px per frame while the wings lift, rise in two fast frames as they beat down.
