---
id: outline/overlap-limb-no-contour
type: rule
title: Draw a limb that passes in front of the body as fill only, with no contour
scope:
  kind: [creature, character]
  view: [side]
  material: any
  colors: [6, 12]
  size: [27, 60]
  not_for:
    - unoutlined styles
    - limbs crossing open background
topic: [outline, readability]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "raised foot 6x7 px over the belly, 0 outline px"
    basis: measured
  - v: "outline 2 px elsewhere, one hex"
    basis: measured
evidence:
  - look: "orange foot rows 80-86 sits on white belly with no navy edge; the 2-px navy contour stays only on the outer silhouette"
sources: [ref-011]
failure_modes:
  - "A contour ring around the foot reads as a hole cut in the body."
---
Keep the thick contour on the outer silhouette only; where a limb lies inside the body, mask the contour out and let hue separate it.
