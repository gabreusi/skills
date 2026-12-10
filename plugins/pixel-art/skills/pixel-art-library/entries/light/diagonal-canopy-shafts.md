---
id: light/diagonal-canopy-shafts
type: rule
title: Cut sun shafts through a dark canopy as diagonal bands one step lighter, aimed at the subject
scope:
  kind: [scene]
  view: any
  material: any
  colors: [36, 81]
  size: [144, 324]
  not_for:
    - "vertical shafts from an overhead opening: light/constant-lift-shaft-overlay"
    - "scenes under 128 px"
topic: [light, composition]
light: [key-top-left]
method: [vector-raster, paint-downscale]
numbers:
  - v: "bands 3-5 px wide, slope 1:1 to 3:2"
    basis: measured
  - v: "one palette step above what each band crosses; no in-between tones"
    basis: guard
evidence:
  - look: "paler stepped diagonal bands cross the blue mountain, x 64-92, y 52-104"
sources: [ref-032]
failure_modes:
  - "Gradient shafts add mid-tones."
---
Lay parallel diagonal bands from the canopy gap to the subject, each one step lighter than what it crosses.
