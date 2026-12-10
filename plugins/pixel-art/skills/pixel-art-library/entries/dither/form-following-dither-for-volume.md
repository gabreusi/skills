---
id: dither/form-following-dither-for-volume
type: rule
title: Under a tight palette, dither between neighbour steps inside a mask that follows the form
scope:
  kind: [creature, character, prop, scene]
  view: any
  material: any
  colors: [2, 24]
  size: [30, 256]
  not_for:
  - palettes with a step for every tone
  - faces and sprites under 24 px
topic: [dither, shading]
method: [index-buffer, parametric-spec]
numbers:
  - v: "right: one 4-7 px checker strip on the terminator"
    basis: measured
evidence:
  - look: "failed: fish in 4 near-identical tones"
  - look: "checker only in an 8x7 px strip along the dome's terminator"
sources: [briefs/the-listener-under-the-ice, ref-128, ref-065]
failure_modes:
- Speckle reads as noise; a field across the form flattens it.
---
Lacking a tone, dither two neighbour steps of one ramp only inside a light-band mask (core shadow, lit top, terminator strip), never across the shape.
