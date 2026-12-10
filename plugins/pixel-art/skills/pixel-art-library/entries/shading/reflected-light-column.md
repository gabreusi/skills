---
id: shading/reflected-light-column
type: rule
title: One column of reflected light inside the outline on the shadow side
scope:
  kind: [item, prop, creature]
  view: any
  material: any
  colors: [8, 19]
  size: [10, 60]
  not_for:
  - matte stone or cloth under 24 px
  - spheres under 10 px
topic: [shading, light]
light: [key-top-left, key-top-right]
method: [hand-grid, parametric-spec]
numbers:
  - v: "0.02 L lighter, 40% less chroma than the core shadow"
    basis: measured
  - v: "1 column wide, between the core shadow and the outline"
    basis: measured
  - v: "sphere 31 px: 2 px, at least 0.04 L below the lit tone"
    basis: measured
evidence:
  - look: "mauve column beside the dark rim"
sources: [ref-004, ref-125, ref-131]
failure_modes:
- A band as light as the lit side breaks the single light.
---
On round forms, run one column of a slightly lighter, desaturated shadow tone just inside the shadow-side outline, so the core shadow floats off the edge.
