---
id: light/facet-specular-parallelogram
type: rule
title: Put a gem's specular as a solid white parallelogram on its most lit facets
scope:
  kind: [item, prop]
  view: any
  material: [gem]
  colors: [22, 49]
  size: [16, 91]
  not_for:
    - shadow facets and prisms under 8 px wide
    - round glossy items (light/specular-highlight-placement)
topic: [light, shading]
light: [key-top-right]
method: [vector-raster, parametric-spec]
numbers:
  - v: "white 127 of 1572 px (about 8%) at step 6"
    basis: measured
  - v: "1 block per face, on 1-3 faces, never touching the outline"
    basis: guard
  - v: "18-42 px: 1-px ridge line; dome 2x2, warm ring"
    basis: measured
evidence:
  - look: "white block parallel to facet edges"
  - look: "a 2x2 white specular, ringed by one lighter step, on the dome"
sources: [ref-078, ref-089]
failure_modes:
  - "Gradient or round speculars make the gem read as glass or plastic."
---
Draw each specular as a flat white block with sides parallel to its facet's edges, near the light-side end of the 1-3 most lit facets, one per facet.
