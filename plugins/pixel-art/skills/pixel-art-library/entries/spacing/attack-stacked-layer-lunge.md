---
id: spacing/attack-stacked-layer-lunge
type: rule
title: Lunge into a strike head first - head moves most, torso less, feet barely
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [attack]
  colors: [12, 25]
  size: [21, 46]
  not_for:
    - "objects being hit (they only shake)"
topic: [spacing, cycle]
method: [frame-by-frame, 3d-prerender]
numbers:
  - v: "on a 31 px figure: head about 5 px, torso about 3, feet 0-2"
    basis: measured
  - v: "free hand about 10 px opposite the weapon arm on contact"
    basis: measured
evidence:
  - look: "head disc dropped toward the strike"
sources: [ref-136]
failure_modes:
  - "Moving the sprite as one block reads as sliding."
---
On contact, shift the head furthest toward the strike, the torso half as far, keep the feet planted, and swing the free arm the other way.
