---
id: process/redraw-deformed-poses
type: anti-pattern
title: Never squash or move a sprite by resampling; redraw the pose on whole pixels
scope:
  kind: [character, creature, prop]
  view: any
  material: any
  motion: [run, jump, attack, secondary]
  colors: [5, 31]
  size: [16, 60]
  not_for:
    - "engine-side squash on HD sprites"
topic: [process, outline]
method: [frame-by-frame, vector-raster]
check: "Flag 2-px outline runs and doubled pixels."
numbers:
  - v: "outline 1 px, limbs apart in every deformed pose"
    basis: measured
  - v: "tilted hat redrawn per key, outline unbroken"
    basis: measured
evidence:
  - look: "1-px outline, rust lines split limbs"
sources: [ref-132, ref-081, ref-022]
failure_modes:
  - "Scaling doubles pixels, closes limb gaps."
---
Redraw each squashed, stretched or tilted pose on whole pixels, then rerun the outline pass; never scale, rotate or blend the sprite.
