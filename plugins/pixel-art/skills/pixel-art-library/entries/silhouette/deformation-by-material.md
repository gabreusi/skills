---
id: silhouette/deformation-by-material
type: rule
title: Cap squash by material - soft bodies about 15%, stiff props 1 px
scope:
  kind: [creature, prop, item]
  view: any
  material: any
  motion: [jump, impact]
  colors: [5, 18]
  size: [8, 28]
  not_for:
    - "coins and rotating rigid props: spacing only"
topic: [silhouette, form]
method: [frame-by-frame]
numbers:
  - v: "soft ball 12x12 to 14x10 on contact; stiff ball at most 1 px"
    basis: measured
  - v: "max deformation 0.15 soft, 0.05 stiff"
    basis: target
  - v: "rigid robot: contact squash no lower than 85-90% height"
    basis: target
evidence:
  - look: "red ball 12x12, blue 14x10 flat"
sources: [ref-132, ref-102]
failure_modes:
  - "A squashed glass bottle reads as rubber."
---
Tag each part with a material and cap its squash: slimes and soft balls deform freely, glass and metal move 1 px at most and show impact by bob or spacing.
