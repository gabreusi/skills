---
id: palette/cast-shared-neutrals
type: rule
title: For a cast of small sprites, share neutrals and one feature dark; give each one signature hue
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [12, 28]
  size: [6, 33]
  not_for:
    - a single hero piece
topic: [palette, readability]
method: [hand-grid, index-buffer]
numbers:
  - v: "cast pool 12-18; 4-8 colors per sprite"
    basis: measured
  - v: "one dark #424955 (L 0.40) for eyes and mouths in 154/162 sprites"
    basis: measured
evidence:
  - look: "one hue per figure, shared browns, greys"
  - look: "neutral chain, family pairs, shared accents"
sources: [ref-057, ref-039, ref-056]
failure_modes:
  - "Per-sprite palettes drift."
---
Build one pool: shared skin, browns, greys, white and one non-black feature dark; then one saturated family per character, used by no other.
