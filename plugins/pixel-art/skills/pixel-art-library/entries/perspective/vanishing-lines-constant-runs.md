---
id: perspective/vanishing-lines-constant-runs
type: rule
title: Rasterize perspective guide lines with one constant run length per segment
scope:
  kind: [scene]
  view: [perspective]
  material: any
  colors: [35, 78]
  size: [134, 300]
  not_for:
    - "organic ridges, where mixed runs read natural"
topic: [perspective, outline]
method: [vector-raster, hand-grid]
numbers:
  - v: "right road edge 2:1 from (153,124) to (199,148)"
    basis: measured
  - v: "run length varies by at most 1 within 10 px"
    basis: guard
evidence:
  - look: "pale edge line, pairs of 2 px per row"
sources: [ref-026]
failure_modes:
  - "Mixed stair lengths make a road edge wobble."
---
Run road edges and rails from one vanishing point; snap each segment to a clean ratio (1:1, 2:1) and let it steepen only between segments.
