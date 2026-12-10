---
id: silhouette/danger-shape-language
type: rule
title: Signal danger by tapering S-curved limbs and a zigzag mouth; friendliness by round masses
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 16]
  size: [44, 99]
  not_for:
    - "rating danger by detail count; count sharp tips"
topic: [silhouette, form]
method: [hand-grid, vector-raster]
numbers:
  - v: "limbs 2-3 px tapering to 1-px tips"
    basis: measured
evidence:
  - look: "flat silhouettes: thin S-curved tentacles vs a round, flat-topped robot"
  - look: "mouth: red and navy pixels alternating in a zigzag"
sources: [ref-073]
failure_modes:
  - "Thick even limbs make a threat look soft."
---
Make threats from S-curved limbs tapering to 1-px tips and a zigzag mouth; make friendly designs from round masses and flat tops.
