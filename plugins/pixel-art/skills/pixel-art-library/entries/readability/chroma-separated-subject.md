---
id: readability/chroma-separated-subject
type: rule
title: Separate an unoutlined subject from a saturated background by chroma and hue, not value
scope:
  kind: any
  view: any
  material: any
  colors: [10, 24]
  size: [46, 175]
  not_for:
    - desaturated backgrounds (saturate the subject instead)
    - subjects whose key part must be saturated, such as potion liquid
topic: [readability, palette]
method: [parametric-spec, vector-raster]
numbers:
  - v: "background C 0.15-0.18; subject base C <= 0.06, hue about 60 deg away, base L within 0.17 of the background"
    basis: measured
  - v: "each boundary 60+ deg hue or 0.12+ L apart"
    basis: guard
evidence:
  - look: "grey-violet body against saturated blue water at similar lightness"
sources: [ref-018, ref-056]
failure_modes:
  - "Subject chroma close to the background's merges the two."
---
Keep the subject's base colors greyed and a wide hue step away from a saturated backdrop, at a similar lightness, so its edge reads by color contrast alone.
