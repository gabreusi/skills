---
id: detail-density/animal-eye-dark-cluster
type: rule
title: Build an animal eye from a dark cluster, one catchlight pixel and a pale arc above
scope:
  kind: [creature]
  view: any
  material: any
  colors: [11, 24]
  size: [78, 175]
  not_for:
    - subjects near 32 px or smaller (no room for a 30-45 px eye)
topic: [detail-density, readability]
method: [hand-grid]
numbers:
  - v: "pupil about 7x4 px; catchlight 1 px in its upper middle; 1-px pale arc 2 px above"
    basis: measured
  - v: "whole eye 30-45 px"
    basis: measured
evidence:
  - look: "near-black pupil rows 110-113, catchlight at (82,111), lavender brow arc above"
sources: [ref-018]
failure_modes:
  - "Overlays or texture crossing the eye erase the catchlight."
---
Read the eye by value contrast and closure: a compact near-black cluster, a single light pixel in its upper half and a thin pale brow arc; draw no eyeball outline.
