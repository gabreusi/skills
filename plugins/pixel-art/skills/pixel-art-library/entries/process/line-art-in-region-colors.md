---
id: process/line-art-in-region-colors
type: rule
title: Sketch each region's boundary in that region's base color so filling gives the flats
scope:
  kind: [character]
  view: any
  material: any
  colors: [12, 25]
  size: [40, 100]
  not_for:
    - "16 px sprites: no room for a line stage"
topic: [process, outline]
method: [hand-grid, index-buffer]
numbers:
  - v: "colors per stage about 4, +1, +5, +5"
    basis: measured
evidence:
  - look: "panel 1 lines in hair maroon, skin tan, nose red; panel 2 the same areas filled"
sources: [ref-113]
failure_modes:
  - "Black sketch lines left inside become heavy interior outlines."
---
Draw lines in each region's base color, flood-fill to flats, add one light plane per material, then highlights; add black only as the last outer contour.
