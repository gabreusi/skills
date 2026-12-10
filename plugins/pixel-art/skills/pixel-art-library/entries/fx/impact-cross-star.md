---
id: fx/impact-cross-star
type: rule
title: Mark a punch contact with a thin cross, a small hot core and shards flying away from the attacker
scope:
  kind: [effect]
  view: [side]
  material: any
  motion: [hit, impact]
  colors: [8, 16]
  size: [22, 48]
  not_for:
    - explosions (fx/blast-star-frame)
topic: [fx]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "1-px red cross 32 tall x 18 wide; 4-6 px yellow core; 3-5 yellow shards"
    basis: measured
  - v: "2 colors per effect, taken from the attacker's palette"
    basis: measured
evidence:
  - look: "red 1-px cross x 147, rows 166-198, centered on the fist; yellow diamond core; yellow shards up-right and right"
sources: [ref-036]
failure_modes:
  - "New effect hues or AA edges break a flat low-color scene."
---
On the contact frame, center a 1-px cross on the hit point, fill a small core, and throw 3-5 shards away from the attacker, all in the attacker's colors.
