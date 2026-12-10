---
id: fx/blast-star-frame
type: rule
title: "Make the blast frame a tapered yellow star with a small white core"
scope:
  kind: [effect]
  view: any
  material: [fire]
  motion: [impact, attack]
  colors: [6, 39]
  size: [10, 66]
  not_for:
    - "droplet or potion splashes"
topic: [fx, silhouette]
light: [emissive]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "4-6 arms, 1:1 and 2:1 stairs to 1-px tips; white core 36 of 395 px"
    basis: measured
  - v: "muzzle flash: 15x13 star, 2-3 px white core, 1 frame"
    basis: measured
evidence:
  - look: "left: 44 px yellow star, 5 tapered arms, white core inside, no outline"
sources: [ref-083, ref-071]
failure_modes:
  - "Orphan specks inside the star read as noise."
---
Draw one frame of a light-yellow star whose 4-6 arms taper to 1-px tips, with a white core of about a tenth of its pixels; never hold it.
