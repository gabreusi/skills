---
id: shading/concave-inverted-ramp
type: rule
title: Shade a bowl or opened shell inverted - dark at the rim, light at the center, inside a banded crust
scope:
  kind: [prop, item]
  view: any
  material: any
  colors: [24, 54]
  size: [34, 75]
  not_for:
    - convex forms (shading/offset-bands-not-concentric)
topic: [shading, form]
method: [parametric-spec, hand-grid]
numbers:
  - v: "crust rim 3-4 px of concentric dark bands"
    basis: measured
evidence:
  - look: "48-px opened sphere: white-blue center, blues darkening outward, then 3-4 px of brown and maroon rings at the rim"
sources: [ref-019]
failure_modes:
  - "Convex shading in a cavity reads as a dome."
---
Lighten a concave interior toward its center and darken it toward the rim, then frame it with concentric crust bands; here bands may follow the outline.
