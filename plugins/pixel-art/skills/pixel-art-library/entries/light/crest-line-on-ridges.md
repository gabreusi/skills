---
id: light/crest-line-on-ridges
type: rule
title: Trace every lit ridge with a 1-px line of the lightest tone, tapering at the tips
scope:
  kind: [scene, prop]
  view: any
  material: [sand]
  colors: [4, 7]
  size: [40, 259]
  not_for:
    - the nearest third of a scene, which takes ripples instead
topic: [light, detail-density]
method: [vector-raster, parametric-spec]
numbers:
  - v: "1 px wide, 4 px long at least, 2:1-3:1 stairs, 1-px tips"
    basis: measured
  - v: "far third 328 crest px, foreground 0"
    basis: measured
evidence:
  - look: "cream 1-px line along a dune ridge, rows 0-20, ending in single pixels"
sources: [ref-123]
failure_modes:
  - "Crest lines broken into dots read as noise."
---
Find ridges where facing flips from lit to shaded and draw a continuous 1-px light line on the lit side; keep crests to the far planes.
