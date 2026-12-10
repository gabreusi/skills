---
id: form/sun-disc-pixel-circle
type: rule
title: Draw a sun or moon as a hand-placed pixel circle with banded halo
scope:
  kind: [scene]
  view: any
  material: [sky, emissive]
  colors: [16, 45]
  size: [107, 384]
  not_for:
  - painterly skies where the sun is a soft glow
topic: [form, light]
light: [dusk, emissive]
method: [hand-grid]
numbers:
  - v: "1-2-3 runs per octant; halo in flat bands"
    basis: target
  - v: "31-px disc, 7-px flats, then runs 3,2,1,1"
    basis: measured
evidence:
  - look: "elliptical sun disc inside its halo bands"
  - look: "the right way, a clean pixel circle"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap, ref-131]
failure_modes:
- A scaled distance field gives an ellipse; straight streaks read as tool marks.
---
Hand-place the disc's stair runs, monotone per octant, inside 2-3 flat halo bands; keep the sky in clean bands with ragged seams, or 1-2 real clouds, not streaks.
