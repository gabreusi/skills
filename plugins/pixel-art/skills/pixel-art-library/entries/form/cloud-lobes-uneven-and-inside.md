---
id: form/cloud-lobes-uneven-and-inside
type: rule
title: Space a cumulus's lobes unevenly and set some inside its outline
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [80, 180]
  size: [57, 129]
  not_for:
    - "small flat clouds of 2-4 bumps"
topic: [form, composition]
method: [procedural, vector-raster]
numbers:
  - v: "rejected: 10 lobes 9-15 px apart, all on the outline; tried: 16 of radius 4-11, 6 inside it"
    basis: target
evidence:
  - look: "failed: lobes evenly spaced along the top, each with the same crescent; a row of balls"
sources: [briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "One smooth lit volume reads as a mass; too many lobes read as clutter."
---
Keep the round lobes, but make their gaps as unequal as their sizes, and set a few smaller ones inside the outline, off the centre, for volume; close hollows between lobes as shaded cloud.
