---
id: readability/icon-glyph-plate
type: rule
title: Put an icon's letter in white 1-px strokes on a darker plate, AA only at stroke ends and corners
scope:
  kind: [icon, ui]
  view: any
  material: any
  colors: [34, 76]
  size: [15, 33]
  not_for:
    - subjects with no plate or mark
topic: [readability, detail-density]
method: [hand-grid, parametric-spec]
numbers:
  - v: "letters 5-8 px wide, 6-7 px tall; plate 2 ramp steps darker than the body"
    basis: measured
  - v: "glyph <= 8x8 px; <= 4 sub-shapes per icon"
    basis: guard
evidence:
  - look: "8x6 px white letter of 1-px strokes on a mid-blue plate; pale sky-blue pixels only at the 4 stroke ends and inner corners"
sources: [ref-028]
failure_modes:
  - "Detailed logos turn to mush at 22 px."
---
Reduce the mark to one 5-8 px glyph of white 1-px strokes on a plate two steps darker than the body; put the next-lighter tone only on stroke ends and inner corners.
