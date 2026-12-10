---
id: depth/aerial-chroma-by-depth
type: rule
title: In a daylit vista, drain chroma and push far planes toward the sky's value and hue
scope:
  kind: [scene]
  view: [perspective]
  material: any
  colors: [22, 60]
  size: [134, 840]
  not_for:
    - night scenes
topic: [depth, palette]
light: [diffuse, key-top-right]
method: [parametric-spec, paint-downscale]
numbers:
  - v: "far C <= .03, mid .05-.08, near .11-.14; far L .50-.60"
    basis: measured
  - v: "far L .70-.83, mid .36-.60, near .17-.30"
    basis: measured
evidence:
  - look: "each farther range is paler and greyer, close to the sky"
  - look: "grey peaks with almost no chroma against a pale teal sky"
sources: [ref-027, ref-035, ref-063]
failure_modes:
  - "Saturated far peaks jump forward."
conflicts:
  - "depth/plane-steps-daylit: far planes dark in side view"
---
Raise chroma far to near; push far planes toward the sky's value and a violet-grey hue.
