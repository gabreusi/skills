---
id: shading/flat-tone-per-face
type: rule
title: Give each planar face one flat tone chosen by its normal; no gradient across a face
scope:
  kind: [prop, tile, item, scene]
  view: any
  material: any
  colors: [8, 65]
  size: [19, 354]
  not_for:
    - curved organic forms
topic: [shading, form]
method: [parametric-spec, vector-raster]
numbers:
  - v: "iso cube: top L .74-.91, lit side .55, dark side .33-.42"
    basis: measured
  - v: "oblique: side = top -0.12 to -0.15 L, hue 20-40 deg to purple"
    basis: measured
evidence:
  - look: "solid faces, the ticked version (f3 soft and f5 pillow are crossed)"
sources: [ref-125, ref-101, ref-029, ref-078]
failure_modes:
  - "Gradients on faces read as plastic."
conflicts:
  - "Top-side step 0.12-0.15 L at 30-65 colors, 0.19-0.58 L at 10-21."
---
Tone each face from its normal against one light shared by all objects; keep it flat, with at most a bright edge line; merge facets under 3 px.
