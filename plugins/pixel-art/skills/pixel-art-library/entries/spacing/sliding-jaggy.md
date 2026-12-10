---
id: spacing/sliding-jaggy
type: rule
title: Animate a slope or hem by sliding one irregular step along it, ends fixed
scope:
  kind: any
  view: any
  material: any
  motion: [sub-pixel, idle, secondary]
  colors: [6, 13]
  size: [18, 78]
  not_for:
    - "lines that must look ruled"
topic: [spacing, outline]
method: [frame-by-frame, procedural]
numbers:
  - v: "triangle: 6 drawings in 800 ms, one extra px travels the 2:1 slope"
    basis: measured
evidence:
  - look: "2:1 white edge, one 1:1 break marked cyan near the right end"
sources: [ref-134]
failure_modes:
  - "Moving the endpoints shifts the whole shape."
---
Insert one off-rhythm step into the line and move it 1-2 px per frame along the line, keeping both ends in place.
