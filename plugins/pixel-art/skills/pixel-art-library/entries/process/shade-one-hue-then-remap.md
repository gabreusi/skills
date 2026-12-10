---
id: process/shade-one-hue-then-remap
type: rule
title: Shade in one hue first, then remap each tone to the hue-shifted ramp by lightness
scope:
  kind: any
  view: any
  material: any
  colors: [9, 40]
  size: [21, 87]
  not_for:
    - 2-4 colors
topic: [process, palette]
method: [index-buffer, parametric-spec]
numbers:
  - v: "draft hue spread < 10 deg, C about .08"
    basis: measured
  - v: "plane shares move under 2 points"
    basis: measured
  - v: "tint within 0.05 L of the grey"
    basis: measured
evidence:
  - look: "shaded in teal alone; the next step keeps the clusters and turns them navy"
  - look: "3 planes, warm grey to violet"
sources: [ref-144, ref-120, ref-131, ref-097]
failure_modes:
  - "Repainting moves cluster edges."
---
Shade in an index buffer of one low-chroma hue; once values work, swap each index for the same-rank step of the shifted ramp, moving no edges.
