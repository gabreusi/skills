---
id: cycle/crest-strip-scroll-period
type: rule
title: Loop a side-view water line by scrolling its crests one period per cycle
scope:
  kind: [scene, tile]
  view: [side]
  material: [water]
  motion: [loop, scroll]
  colors: [14, 31]
  size: [35, 78]
  not_for:
    - "open seas with depth"
topic: [cycle, tiling]
method: [procedural]
numbers:
  - v: "4-row strip, 4 cyans; crests 3-6 px with 1-2 foam px"
    basis: measured
  - v: "about 14 px per 12 frames; 28 px period closes in 24"
    basis: measured
evidence:
  - look: "52-px strip, crest at x 31, dark end caps"
  - look: "frame 12: crest at x 17, a new one at x 45"
sources: [ref-022]
failure_modes:
  - "A period not matching the loop jumps at the seam."
---
Scroll the crest pattern so one period passes per loop, and end the strip in fixed dark caps.
