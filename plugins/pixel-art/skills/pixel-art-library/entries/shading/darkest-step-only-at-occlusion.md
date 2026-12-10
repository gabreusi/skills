---
id: shading/darkest-step-only-at-occlusion
type: rule
title: Spend the darkest step only in deepest cores, at the base and beside holes
scope:
  kind: [tile, prop]
  view: any
  material: [grass, bark]
  colors: [4, 18]
  size: [54, 163]
  not_for:
    - outlines; this is an interior tone
topic: [shading, palette]
method: [procedural, hand-grid]
numbers:
  - v: "grass: 3-5% (ref-094), 2-3% (ref-092) of pixels"
    basis: measured
  - v: "ref-139: one navy (L 0.31, h 260) on 1% of pixels"
    basis: measured
evidence:
  - look: "navy only inside the teal core"
  - look: "navy appears only inside the trunk's holes and forks"
sources: [ref-094, ref-092, ref-139]
failure_modes:
  - "Darkest spread widely reads as dirt."
---
Place the darkest step last, only in the deepest mass cores, where teeth meet the base, or beside holes and the ground; never next to base or lit tones. A cool navy reads as depth.
