---
id: palette/slime-ramp-toward-yellow
type: rule
title: Shade slime in 4 tones turning yellow; lightest as an underside band
scope:
  kind: [creature, prop, effect]
  view: any
  material: [slime]
  colors: [8, 16]
  size: [20, 90]
  not_for:
    - opaque bark or leaves
topic: [palette, shading]
method: [parametric-spec, hand-grid]
numbers:
  - v: "L .56/.82/.95 + white; h 156, 136, 121; area 23/68/7/2%"
    basis: measured
  - v: "specular under 3%, 2x2 at most"
    basis: guard
  - v: "band 1-2 px inside down-facing contours only"
    basis: measured
evidence:
  - look: "green base, dark creases, yellow bands under lobes, 2x2 white"
sources: [ref-086]
failure_modes:
  - "Soft speculars or a band on every edge read as plastic."
---
Fill flat base; put 1-4 px shadow clusters in creases; run the lightest tone along each lobe's underside; end with a hard white specular.
