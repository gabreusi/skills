---
id: shading/cloud-by-hue
type: rule
title: Shade a sunlit cumulus by hue at nearly constant value
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [7, 37]
  size: [87, 405]
  not_for:
    - storm or night clouds with dark undersides
topic: [shading, ramp]
light: [dusk, key-side, key-top-left]
method: [procedural, vector-raster]
numbers:
  - v: "6 tones within L 0.78-0.95; hue 270 in shadow through 340 to 20 in light; chroma 0.03-0.10"
    basis: measured
  - v: "far side: violet at equal L, +20-30 deg"
    basis: measured
evidence:
  - look: "lavender pockets inside pink lobes, same lightness"
sources: [ref-014, ref-076]
failure_modes:
  - "Darkening the underside by value makes a dirty gray cloud."
conflicts:
  - "Day sky (ref-076): shadows drop to L .72 too."
---
Rotate hue, not value: lavender pockets, pink lobes, warm white tops facing the sun, all above L 0.75. Light each lobe from one side; reuse the far streak colors as the darkest cloud tones.
