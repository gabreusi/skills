---
id: palette/sea-gradient-light-at-horizon
type: rule
title: Grade open sea from light cyan at the horizon to dark blue at the bottom, under a white horizon row
scope:
  kind: [scene]
  view: [perspective]
  material: [water]
  colors: [11, 24]
  size: [175, 393]
  not_for:
    - "a painting: transfer ramp and values only"
    - "sunset or top-down seas"
topic: [palette, depth]
light: [diffuse]
method: [parametric-spec, paint-downscale]
numbers:
  - v: "5-6 water steps 0.03-0.08 L apart, hue about -48 deg dark blue to light cyan"
    basis: measured
  - v: "one bright row at the horizon (y about 36 of 160)"
    basis: measured
evidence:
  - look: "white row over the lightest water"
sources: [ref-109]
failure_modes:
  - "Quantized gradients become wide bands."
---
Band the water by rows, lightest at the horizon where it mirrors the sky, darkest at the bottom; separate sea and sky with one near-white row.
