---
id: cycle/head-tilt-by-feature-shift
type: rule
title: Tip a face up or down by sliding eyes, brows and mouth inside a fixed head shape
scope:
  kind: [character]
  view: [front, three-quarter]
  material: any
  motion: [idle]
  colors: [16, 36]
  size: [40, 90]
  not_for:
    - "heads under 20 px"
topic: [cycle, form]
method: [frame-by-frame, modular-cutout]
numbers:
  - v: "3 px per in-between, 6 px total on a 60-px head"
    basis: measured
evidence:
  - look: "rest: brows near row 99, eyes row 110"
  - look: "key: brows row 93, eyes row 104, hair outline unchanged, mouth wavy"
sources: [ref-006]
failure_modes:
  - "Redrawing the head mass makes it wobble."
---
Keep the head and hair silhouette still; move the features up (face tips back) or down a few px per drawing, and change brow slant and mouth only at the key.
