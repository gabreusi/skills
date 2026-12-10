---
id: timing/contrast-flash-puff
type: rule
title: Open an impact with a dark frame, one flash frame, then the full-size burst
scope:
  kind: [effect]
  view: any
  material: any
  colors: [6, 16]
  size: [16, 66]
  motion: [impact, hit]
  not_for:
    - continuous emitters (chimneys)
    - "grounds under L 0.3: no dark frame"
topic: [timing, fx]
method: [frame-by-frame]
numbers:
  - v: "dark blob 6-10 px; flash L > 0.85; 97 px flash to 201 px puff in 1 frame"
    basis: measured
  - v: "10 frames x 100 ms: dark, flash, 8 puff and breakup"
    basis: measured
  - v: "explosion: dark, then white disc, 80 ms each, 40% of peak width"
    basis: measured
evidence:
  - look: "dark ball, pale star, full puff, sparks"
sources: [ref-129, ref-083]
failure_modes:
  - "A flash held 2+ frames or a growing cloud feels soft."
---
Show one frame of a small dark blob, one pale flash, then the puff at its largest; later frames only shrink and break it.
