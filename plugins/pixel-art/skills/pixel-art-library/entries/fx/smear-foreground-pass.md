---
id: fx/smear-foreground-pass
type: rule
title: Draw a near-foreground object whipping past as horizontal streaks, then settle debris
scope:
  kind: [scene]
  view: [side]
  material: any
  colors: [13, 28]
  size: [65, 145]
  motion: [scroll]
  not_for:
    - slow layers that stay on screen
topic: [fx, spacing]
method: [frame-by-frame]
numbers:
  - v: "on screen about 5 frames at 80 ms; then about 8 frames of leaf settle (changed px 1353 down to 37)"
    basis: measured
  - v: "one 2 px camera shake, on the later in-front rock pass (frame 45)"
    basis: measured
evidence:
  - look: "gray rock drawn as horizontal streak bands"
sources: [ref-111]
failure_modes:
  - "A sharp passer drawn whole each frame strobes."
---
Render the passer as streak bands for its few frames on screen, shake the view once, then let a few leaves drift down and settle.
