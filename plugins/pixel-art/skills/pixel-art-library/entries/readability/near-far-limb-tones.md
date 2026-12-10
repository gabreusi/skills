---
id: readability/near-far-limb-tones
type: rule
title: Code near and far limbs as two tones of one hue family, 0.2-0.4 L apart
scope:
  kind: [character, creature]
  view: [side]
  material: any
  colors: [4, 15]
  size: [21, 64]
  not_for:
    - limbless subjects
    - 16 px sprites, 1-px limbs
topic: [readability, depth]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "near L .89, far L .47 (step .42); far hue +23 deg"
    basis: measured
  - v: "far .21, near .43"
    basis: measured
evidence:
  - look: "pale near arm and leg over dark-blue far ones"
  - look: "near legs are brown and far legs near-black, with no line between"
sources: [ref-121, ref-117]
failure_modes:
  - "One tone for all limbs merges legs in compressed poses."
conflicts:
  - "4-step ramp: far = darkest step, 0.2 L down"
---
Fill near-side limbs in a light tone and far-side limbs in a dark tone of the same hue, with no other shading, so overlapping limbs separate by value.
