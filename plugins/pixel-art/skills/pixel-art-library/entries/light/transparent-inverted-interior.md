---
id: light/transparent-inverted-interior
type: rule
title: Shade a transparent body inverted - dark toward the light, a light crescent on the far side
scope:
  kind: [item, prop, creature]
  view: any
  material: [water, glass, slime, gem]
  colors: [12, 20]
  size: [12, 48]
  not_for:
    - "opaque or faceted bodies"
topic: [light, shading, outline]
light: [key-top-left]
method: [hand-grid, parametric-spec]
numbers:
  - v: "darks L .40-.46 toward light; crescent L .53-.58, 25-35% wide"
    basis: measured
  - v: "no outline pixel below L .35 next to the bright far-side pixels"
    basis: guard
evidence:
  - look: "bead: dark upper left, light crescent lower right"
sources: [ref-143]
failure_modes:
  - "Lit-side-bright shading makes a drop read as a solid ball."
---
Fill the light-facing half with two flat darks, leave a lighter crescent opposite, and recolor the outline beside that crescent in a saturated mid blue instead of the darkest step.
