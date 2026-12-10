---
id: texture/field-tone-patches-large-and-rare
type: rule
title: Tone a meadow with large, infrequent patches, not dense short streaks
scope:
  kind: [scene]
  view: any
  material: [grass, ground]
  colors: [80, 180]
  size: [213, 480]
  not_for:
    - "tiles and small sprites"
topic: [texture, detail-density]
method: [procedural]
numbers:
  - v: "rejected streaks 9-13 x 1.5 px at 0.9-1.4 tone steps; chosen 18-30 x 2.4 px at 0.45-0.8, tuft tips one tone up"
    basis: measured
evidence:
  - look: "chosen: patches 18-30 px long with calm ground between; the horses read first"
sources: [briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "Dense short streaks in every tone read as too colourful and fight the subjects."
---
Tone a field in large patches of neighbouring tones that follow the land, with quiet stretches between; keep the ramp's ends and bright tuft tips for few places.
