---
id: readability/named-things-are-findable
type: anti-pattern
always: true
title: "Every thing the request names can be found and named cold in the finished piece"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "things asked to be hidden or hinted"
topic: [readability, composition]
check: "A reader who has not seen the request names what is in the piece at 1x; flag each requested thing missed."
evidence:
  - look: "failed: a sunken ship asked for in the distance, drawn as dark shapes at the frame's edges that nobody found"
sources: [briefs/2026-12-13-sea-hero-owner-review]
failure_modes:
  - "Raising a far thing's contrast steals the focus: enlarge or move it instead."
---
Tick the request's list against the composed piece: a thing lost to low contrast, the crop or its size is redrawn larger or clearer, or cut and reported.
