---
id: framing/subject-share-of-frame
type: rule
title: 'Crop so the subject gets the pixels: 35-45% of the frame'
scope:
  kind: [scene]
  view: any
  material: any
  colors: [16, 45]
  size: [107, 384]
  not_for:
  - vistas whose subject is the landscape itself
  - tiles and sprites
topic: [framing, composition]
method: [index-buffer]
numbers:
  - v: "subject (figure plus its props) covers 35-45% of the frame; ground under 15%"
    basis: target
  - v: "compare 2-3 crops or viewpoints in the thumbnail pass"
    basis: target
evidence:
  - look: "framing too wide: mud fills the lower third while the figure gets about 24x24 px"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap]
failure_modes:
- A generic wide frame gives the most pixels to the least important area.
---
In the thumbnail pass, try 2-3 crops and camera heights and keep the one where the subject and its action fill 35-45% of the frame; cut anything that does not motivate the story (a ground that just drops away).
