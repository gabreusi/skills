---
id: composition/foreground-mass-frames-focus
type: rule
title: Frame a landscape with a flat dark foreground mass entering from the canvas edge
scope:
  kind: [scene]
  view: any
  material: [foliage, bark]
  colors: [8, 81]
  size: [144, 840]
  not_for:
    - lone objects
topic: [composition, depth]
method: [vector-raster, paint-downscale]
numbers:
  - v: "masses L < .30 on 2-3 sides, 30-40% of the frame (forest 55-70%)"
    basis: measured
  - v: "one-color branch L .49 across 50% x 65%; detail at tips"
    basis: measured
evidence:
  - look: "black canopy both sides, white funnel to the falls"
  - look: "one flat grey-violet branch crosses in front of the white sky"
sources: [ref-063, ref-030, ref-032]
failure_modes:
  - "A shaded frame pulls focus."
---
Bring the flat darkest mass in from 1-3 edges; leave a light window to the focus.
