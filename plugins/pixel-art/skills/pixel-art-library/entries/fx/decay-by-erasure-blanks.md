---
id: fx/decay-by-erasure-blanks
type: rule
title: "Decay a strike by keeping shrinking subsets of it, with blank frames between"
scope:
  kind: [effect]
  view: any
  material: [emissive]
  motion: [impact]
  colors: [8, 16]
  size: [40, 90]
  not_for:
    - "sustained effects, which loop without blanks"
topic: [fx, timing]
method: [procedural, frame-by-frame]
numbers:
  - v: "effect px 183, 82, 39, 9, each a subset of the last"
    basis: measured
  - v: "blank decay frames 9 and 11 between drawn ones"
    basis: measured
  - v: "1-px floor line lit under drawn frames, off on blanks"
    basis: measured
evidence:
  - look: "panels 7-12: 2 bolts, blank, V bits on the old path, blank, 3 bits"
sources: [ref-082]
failure_modes:
  - "New pieces read as a second strike."
---
After the last full bolt keep only pieces on its own path, about half each drawing, with an empty frame between drawings.
