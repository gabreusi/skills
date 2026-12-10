---
id: aa/inner-step-pixel
type: rule
title: Soften an outline slope with one mid-tone pixel inside each step corner
scope:
  kind: [item, prop, character, creature]
  view: any
  material: any
  colors: [4, 69]
  size: [22, 300]
  not_for:
    - 1:1 diagonals and straight runs
topic: [aa, outline]
method: [hand-grid, parametric-spec]
numbers:
  - v: "one #595652 pixel per step on a 1:2 slope held over 22 rows"
    basis: measured
  - v: "apple: inner end of 2+ runs, lit side only; block: 1 px per corner"
    basis: measured
evidence:
  - look: "gray px in each navy step"
sources: [ref-087, ref-068, ref-066, ref-024]
conflicts:
  - "ref-024 (46 colors): also on long 1:1 skin-black edges."
failure_modes:
  - "AA halos outside the outline blur it."
---
On 1:2 and 2:1 slopes, put one mid-ramp pixel inside each step corner where outline meets light fill; never AA toward the background.
