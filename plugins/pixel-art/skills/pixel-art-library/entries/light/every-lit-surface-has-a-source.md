---
id: light/every-lit-surface-has-a-source
type: anti-pattern
title: Every lit surface needs a visible, physically plausible source
scope:
  kind: [scene]
  view: any
  material: any
  colors: [16, 84]
  size: [107, 384]
  not_for:
  - flat graphics, UI and icons
topic: [light, composition]
light: [emissive, low-light, night]
method: [index-buffer]
check: Flag regions 0.25 L above the median with no emissive color within 1/4 canvas.
numbers:
  - v: "failed test: a fish-lit cone and a light pillar with no possible source"
    basis: measured
evidence:
  - look: "cyan light column under the ice, no possible source"
  - look: "right way: 8-10 px peach shaft, leaf-notched"
sources: [briefs/the-listener-under-the-ice, briefs/the-listener-under-the-ice, ref-008]
failure_modes:
- Invented light reads as a rendering error.
---
List the light sources first; every highlight, pool or rim comes from one, in or near the frame.
