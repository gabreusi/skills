---
id: readability/saturated-prop-on-neutral-ground
type: rule
title: Set unoutlined saturated props on a flat neutral ground; the darkest local step is the silhouette
scope:
  kind: [item, prop]
  view: any
  material: any
  colors: [24, 54]
  size: [34, 75]
  not_for:
    - saturated grounds (readability/chroma-separated-subject); thin forms or faces
topic: [readability, outline]
method: [parametric-spec, hand-grid]
numbers:
  - v: "ground C < 0.04, L about 0.60; props C 0.15-0.22"
    basis: measured
  - v: "30%+ of each prop across the notan cut from the ground"
    basis: guard
evidence:
  - look: "50-px globe on grey slate with no contour: edge pixels are deep blue sea or tan land, the shadow side darkest"
sources: [ref-019]
failure_modes:
  - "A prop at the ground's value and chroma merges into it."
---
Skip the outline on round props: end each on its own darkest step on the shadow side, on one flat near-grey ground.
