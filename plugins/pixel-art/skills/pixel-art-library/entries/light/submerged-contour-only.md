---
id: light/submerged-contour-only
type: rule
title: Below a waterline, drop the fill and keep only a 1-px contour in a hue between body and water
scope:
  kind: [character, creature, prop]
  view: any
  material: [water, skin]
  colors: [16, 36]
  size: [56, 124]
  not_for:
    - "murky or opaque water"
topic: [light, outline]
method: [vector-raster, parametric-spec]
conflicts:
  - "cycle/underwater-row-sine-shift tints the submerged fill instead (side or top-down water tiles)"
numbers:
  - v: "contour mid magenta between skin and water; lozenges 0.06 L darker than water"
    basis: measured
evidence:
  - look: "dry caps filled mauve; underwater only orchid rings, darker cyan lozenges"
sources: [ref-006]
failure_modes:
  - "A translucent overlay breeds blended colors."
---
Fill the part above water as usual; under the surface draw only its contour in a mid tone between body and water, and add 2-3 px darker water lozenges beneath each part.
