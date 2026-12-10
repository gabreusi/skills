---
id: fx/facet-shine-sweep
type: rule
title: Animate a gem or ice shine as a window lighting whole facets, slow-fast-slow
scope:
  kind: [item, icon, prop, scene]
  view: any
  material: [gem, ice]
  motion: [loop]
  colors: [5, 16]
  size: [21, 184]
  not_for:
    - round glossy bodies (ease the highlight area)
topic: [fx, timing, light]
method: [frame-by-frame, procedural]
numbers:
  - v: "8 frames; window widths 2, 6, 8, 16, 17, 4, 0, 33 of 33 px"
    basis: measured
  - v: "round body instead: highlight area 37 -> 581 px and back"
    basis: measured
  - v: "ice: 6 x 100 ms, peak 242 px mid-sweep, 3.3 s rest"
    basis: measured
evidence:
  - look: "right facets at the top steps (f16: left)"
  - look: "two teal planes white, rest teal"
sources: [ref-090, ref-098]
failure_modes:
  - "A band sliding across facets breaks the cut."
---
Sweep an x-window across the gem, slow, wide and fast, quick out; lift every facet whose center is inside it to the top steps; then idle.
