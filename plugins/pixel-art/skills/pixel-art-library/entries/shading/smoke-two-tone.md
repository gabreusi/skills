---
id: shading/smoke-two-tone
type: rule
title: Shade flat smoke with one highlight cluster per lobe, dropped on small fragments
scope:
  kind: [effect]
  view: any
  material: [smoke]
  colors: [8, 16]
  size: [16, 34]
  not_for:
    - large explosions (add a mid tone)
topic: [shading, fx]
light: [key-top-left]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "highlight 0.10-0.15 L above the body; none under about 20 px of body"
    basis: measured
  - v: "smoke at least 0.3 L darker than the field"
    basis: target
evidence:
  - look: "third panel: lighter cluster on each lobe's upper left"
sources: [ref-129]
failure_modes:
  - "A highlight on a 2-px fragment becomes a noisy pixel."
---
Body tone plus one highlight on each lobe's light side; no outline, AA or dither.
