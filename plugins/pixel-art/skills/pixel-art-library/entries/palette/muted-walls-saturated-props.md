---
id: palette/muted-walls-saturated-props
type: rule
title: Keep room walls and decor in one muted ramp; give props the saturated ramps
scope:
  kind: [scene, prop]
  view: any
  material: any
  colors: [20, 43]
  size: [170, 381]
  not_for:
    - "a lone prop"
topic: [palette, detail-density]
light: [diffuse]
method: [parametric-spec, index-buffer]
conflicts:
  - "palette/only-focal-object-saturated: one-subject scenes"
numbers:
  - v: "walls C .04-.07, props C .15-.21"
    basis: measured
  - v: "posters and frames: 3 wall-ramp colors, 1-px line icons"
    basis: measured
evidence:
  - look: "green sofa and orange vase on a flat slate wall"
  - look: "rows 114-132: posters as pale slate 1-px lines"
sources: [ref-106]
failure_modes:
  - "Saturated walls compete with props."
---
Paint walls flat in the middle steps of one muted ramp, decor from it too; save saturated ramps for props.
