---
id: proportion/anime-face-low-eye-line
type: rule
title: Set anime eyes 0.6-0.66 down the head, just above the jaw's turn
scope:
  style: [anime]
  kind: [character]
  element: face
  view: [front, three-quarter]
  material: any
  colors: [20, 48]
  size: [60, 117]
  not_for: [realistic heads, cute faces]
topic: [proportion]
method: [hand-grid]
numbers:
  - v: "frontal head 100 px (hair 17, chin 117): eyes 82 (0.65), jaw turns 90-96, neck 11 px"
    basis: measured
  - v: "three-quarter, tilted, head 73 px: eyes 41 (0.56)"
    basis: measured
evidence:
  - look: "eyes 0.65; short jaw"
  - look: "eyes 0.56, tilted head"
sources: [ref-024, ref-009]
failure_modes:
  - "Eyes at mid-head read realistic."
conflicts:
  - "front-face-quarters: eyes 0.5 (realistic)"
---
Measure from the hair crown to the chin: eye centres at 0.6-0.66, about a tenth of the head above where the jaw turns diagonal; eyes to chin about a third; in a front bust show at most 0.1 head of neck.
