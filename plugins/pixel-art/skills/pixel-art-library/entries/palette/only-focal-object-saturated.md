---
id: palette/only-focal-object-saturated
type: rule
title: In a neutral scene, let only the focal object and one linked prop carry chroma
scope:
  kind: [scene]
  view: any
  material: any
  colors: [14, 60]
  size: [171, 960]
  not_for:
    - saturated backdrops
topic: [palette, readability]
light: [diffuse, key-top-right]
method: [parametric-spec, index-buffer]
numbers:
  - v: "focal ramp 4 steps C .07-.13; rest C < .05"
    basis: measured
  - v: "C < .06 on 90% of px; focal C .10-.15, < 5%"
    basis: measured
  - v: "C > .12 in the subject box only, <= 3%"
    basis: measured
evidence:
  - look: "teal car on a slate street"
  - look: "a saturated pink tree against muted grey-violet roofs"
sources: [ref-075, ref-063, ref-061, ref-043]
failure_modes:
  - "Vivid color on every prop kills the focus."
---
Build the scene in one cool-neutral ramp; only the focal object gets a saturated ramp.
