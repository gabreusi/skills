---
id: silhouette/squash-keeps-area
type: rule
title: Trade height for width when squashing so the pixel count stays near rest
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [run, jump, idle]
  colors: [5, 24]
  size: [13, 46]
  not_for:
    - "rigid props"
topic: [silhouette, spacing]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "pose strip: 171-187 px vs 183 at rest; peak stretch 213 (+20%)"
    basis: measured
  - v: "jump poses 58-80 px, within ±20%"
    basis: measured
  - v: "idle: 1 px taller means 2 px narrower (27 to 25)"
    basis: measured
evidence:
  - look: "stretched leap pose about 24x15, 1-px outline, rust limb lines"
sources: [ref-132, ref-102, ref-074]
failure_modes:
  - "A squash that shrinks reads as lost mass; exact area everywhere looks stiff."
---
Keep each squash or stretch pose's pixel count within about 10% of rest by widening what you shorten; only the peak stretch may grow to 20%.
