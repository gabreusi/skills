---
id: palette/grass-ramp-teal-shadows
type: rule
title: Ramp grass from yellow-green lights to teal-blue darks, chroma falling
scope:
  kind: [tile, prop, scene]
  view: any
  material: [grass]
  colors: [5, 36]
  size: [22, 682]
  not_for:
    - "sand, snow: move the hue"
topic: [palette, ramp]
method: [parametric-spec, procedural]
numbers:
  - v: "5 steps, L .94/.82/.64/.51/.36, hue 127 to 264, C .18 to .04"
    basis: measured
  - v: "h 172-192 to 115 dark to light; step about .06 L"
    basis: measured
  - v: "5 steps L .44-.76, +20 deg to yellow; darkest C about .04"
    basis: measured
evidence:
  - look: "swatches run from lime through green and teal to navy as they darken"
sources: [ref-094, ref-092, ref-093, ref-064]
failure_modes:
  - "One-hue ramps go flat; gray darks muddy."
---
Share one grass ramp for blades and ground: lights turn yellow-green, each darker step turns toward teal then blue with less chroma; hue stays monotonic with L.
