---
id: form/hair-halo-highlight
type: rule
title: Put an anime hair highlight as 3-6 flat blobs on an arc near the crown
scope:
  style: [anime]
  kind: [character]
  view: [front, three-quarter]
  material: [hair]
  colors: [18, 39]
  size: [68, 151]
  not_for:
    - sprites near 32 px; realistic hair
topic: [form, light]
method: [hand-grid]
numbers:
  - v: "arc about 20% of head height below the crown; blobs 4-10 px wide"
    basis: measured
  - v: "highlight +35 deg hue, +0.27 L over the hair base; no AA"
    basis: measured
evidence:
  - look: "lilac blobs in a row across blue strands"
sources: [ref-009]
failure_modes:
  - "A halo brighter than the face steals the focus."
---
Place the blobs last, over the strands, in one row following the head curve; keep them at least 0.05 L below the skin base or under 1% of px.
