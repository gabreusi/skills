---
id: outline/irregular-slope-run-pattern
type: rule
title: Draw an in-between slope as a repeating pattern of n and n+1 runs
scope:
  kind: any
  view: any
  material: any
  colors: [22, 48]
  size: [24, 127]
  not_for:
    - "curves: outline/monotonic-slope-runs"
topic: [line, outline]
method: [hand-grid, vector-raster]
numbers:
  - v: "runs differ by at most 1, e.g. 2,2,3 repeated"
    basis: measured
  - v: "clean slopes: flat, 1:1, 2:1, 3:1, 4:1, vertical"
    basis: measured
evidence:
  - look: "black steep line alternating 2-px and 1-px steps (drawn 2x as 4 and 2)"
sources: [ref-088]
failure_modes:
  - "Arbitrary run lengths make a straight edge wobble."
---
Use one constant run for clean slopes; for slopes between n and n+1, spread n and n+1 runs by a Bresenham remainder into a fixed repeat.
