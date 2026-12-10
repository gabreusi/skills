---
id: light/vessel-liquid-shaded-on-light-side
type: rule
title: Seen from above, shade the liquid in a cup on the side nearest the light, where the wall blocks it
scope:
  kind: [item, prop]
  view: [top-down]
  material: [liquid, water]
  colors: [12, 25]
  size: [47, 106]
  not_for:
    - "side views of a liquid surface"
topic: [light, shading]
light: [key-top-left]
method: [vector-raster, parametric-spec]
numbers:
  - v: "shadow covers 40-60% of the disc under a low light"
    basis: measured
evidence:
  - look: "inside a grey wall ring: near-black upper-left half, foam-lit lower-right half"
sources: [ref-015]
failure_modes:
  - "Lighting the near side reads as a dome, not a filled cup."
---
Put the dark crescent on the liquid's light-facing side, under the rim, and let the far side catch the light.
