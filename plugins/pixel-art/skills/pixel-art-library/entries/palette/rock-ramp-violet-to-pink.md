---
id: palette/rock-ramp-violet-to-pink
type: rule
title: Ramp sunlit desert rock from blue-violet shadows to pink lights, with no yellow
scope:
  kind: [scene, prop]
  view: any
  material: [stone]
  colors: [35, 78]
  size: [134, 300]
  not_for:
    - "cool grey stone or night scenes"
topic: [palette, ramp]
light: [key-top-left]
method: [parametric-spec, index-buffer]
numbers:
  - v: "4-5 steps, h 288 L .48 to h 350 L .70, +15-20 deg per step"
    basis: measured
evidence:
  - look: "pink lit faces, blue-violet shadow fluting"
sources: [ref-026]
failure_modes:
  - "Yellowed lights turn red rock orange and flat."
---
Rotate the rock's hue toward pink as it lightens and toward blue-violet as it darkens; draw fluting as 1-px light/shadow columns, no edges.
