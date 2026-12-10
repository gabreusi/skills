---
id: cycle/hanging-cloth-sine-row-offset
type: rule
title: Wave a banner or flag by offsetting rows with a travelling sine, pinned at the rod
scope:
  kind: [prop]
  view: [front, side]
  material: [cloth]
  motion: [loop]
  colors: [4, 7]
  size: [30, 200]
  not_for:
    - fold placement, which this loop does not make
topic: [cycle, spacing]
method: [procedural, frame-by-frame]
numbers:
  - v: "shift round(A sin(2 pi (d/L - t/N)) f(d)); A 1-2 px; L cloth length"
    basis: measured
  - v: "N 10 x 120 ms, 5 for small flags; top 16 of 190 rows still"
    basis: measured
evidence:
  - look: "rows 0-15 unchanged; changes on emblem edges, sides and tatters below"
sources: [ref-084]
failure_modes:
  - "Fractional offsets blur; shifted rows gap the outline."
---
Offset each row (columns for a horizontal flag) by whole pixels, ramping f(d) from 0 at the attachment to 1 at the free edge; redraw the outline and clean orphans after.
