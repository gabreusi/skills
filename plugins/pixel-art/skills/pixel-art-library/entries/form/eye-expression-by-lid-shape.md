---
id: form/eye-expression-by-lid-shape
type: rule
title: Set a small eye's emotion by the lid's geometry before any interior detail
scope:
  style: [anime]
  element: eye
  kind: [character]
  view: any
  material: any
  colors: [8, 60]
  size: [8, 24]
  not_for:
    - eyes of 1-2 px
topic: [form, readability]
method: [hand-grid, parametric-spec]
numbers:
  - v: "flat lid over the top 60% of the iris = bored; 3x3 iris in full sclera = shock"
    basis: measured
  - v: "round arc open; dip to the nose angry; 1:1 almond sharp"
    basis: measured
evidence:
  - look: "24-px eye: lid a shallow slope of 6-8 px runs covering the iris top, only 2 iris rows visible"
sources: [ref-020]
failure_modes:
  - "Changing only the iris leaves every expression the same."
---
Choose the lid shape from the emotion first; keep the construction and vary lid height for blink keys.
