---
id: recipe/small-glossy-item
type: recipe
title: Build order for a small round glossy item (8-48 px)
scope:
  kind: [item, prop, creature]
  view: any
  material: [fruit, slime, glass]
  colors: [10, 25]
  size: [8, 48]
  not_for:
  - faceted or straight forms (gems, blades)
topic: [process]
method: [hand-grid]
steps: [palette/two-branch-hue-ramp, shading/offset-bands-not-concentric, shading/core-band-at-terminator, shading/reflected-light-column, outline/selective-by-light-quadrant, light/specular-highlight-placement, aa/inner-step-pixel, form/color-only-cavity]
numbers:
  - v: "silhouette, base, shadow, light, bounce, outline, highlight, accent"
    basis: measured
  - v: "colors per pass 2,5,7,7,9,12,13,15,15 (potion)"
    basis: measured
evidence:
  - look: "the finished apple, 12x13 px, with a small light highlight"
sources: [ref-004, ref-068, ref-114]
---
Block a mirrored stair-step silhouette, fill the base, then apply the steps in order, checking at 1x.
