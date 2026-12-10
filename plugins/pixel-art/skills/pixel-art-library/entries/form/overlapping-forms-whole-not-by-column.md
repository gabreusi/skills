---
id: form/overlapping-forms-whole-not-by-column
type: rule
title: Paint each form of an overlapping row whole, furthest first, never by giving each column to the nearest one
scope:
  kind: [scene]
  view: any
  material: any
  colors: [80, 180]
  size: [213, 480]
  not_for:
    - "flat one-tone silhouette bands"
topic: [form, depth]
method: [procedural]
numbers:
  - v: "17 peaks split by nearest-peak columns: every valley ended in a vertical seam"
    basis: measured
evidence:
  - look: "failed: straight vertical cuts from each valley down to the base, between a lit and a shaded face"
sources: [briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "A partition by columns reads as cut paper."
---
Draw each peak, hill or roof of a row as its own complete shape with its own light and shadow, back to front, so where two meet the nearer one's flank overlaps the other along its slope.
