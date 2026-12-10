---
id: form/odd-even-width-center-feature
type: rule
title: Match a tiny symmetric face's center feature to its width - 1 px if odd, 2 px if even
scope:
  kind: [character, creature, icon]
  view: [front]
  material: any
  colors: [2, 7]
  size: [5, 18]
  not_for:
    - "faces seen at an angle"
topic: [form, readability]
method: [hand-grid]
numbers:
  - v: "skulls 7-12 px wide, odd and even, with and without nose"
    basis: measured
evidence:
  - look: "odd-width skulls center a 1-px nose; even ones a 2-px bridge or none"
sources: [ref-127]
failure_modes:
  - "A 1-px nose on an even width sits off center."
---
Choose the width first: odd widths take a centered 1-px nose or mouth, even widths a 2-px one; then mirror-check at 1x.
