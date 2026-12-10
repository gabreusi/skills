---
id: light/emissive-reserve
type: rule
title: Reserve the brightest colors for light sources; glowing bodies stay in the scene key
scope:
  kind: [scene, prop]
  view: any
  material: any
  colors: [6, 45]
  size: [107, 384]
  not_for:
  - day scenes; UI glow
topic: [light, palette]
light: [emissive, night, low-light]
method: [index-buffer, hand-grid]
numbers:
  - v: "failed test: tent fabric took emissive orange"
    basis: measured
  - v: "non-emitters L <= .60; top color < 1% of px"
    basis: measured
  - v: "warm light < 1%: sun, town lights, glints"
    basis: measured
evidence:
  - look: "tent body as bright as its doorway"
  - look: "cream only on moon and stars"
sources: [briefs/the-listener-under-the-ice, ref-007, ref-051]
failure_modes:
- Bright non-sources steal the focal point.
---
Keep the top 1-2 values for sources and their echoes (flame, sun, lamp core); lamp bodies stay in the key.
