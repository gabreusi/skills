---
id: cycle/water-scroll-base-redraw-net
type: rule
title: Loop water as a scrolled two-blue tile under a net redrawn per frame
scope:
  kind: [tile, scene]
  view: [top-down, side]
  material: [water]
  motion: [loop]
  colors: [8, 16]
  size: [16, 64]
  not_for:
    - stormy water and perspective seas
topic: [cycle, texture, tiling]
method: [procedural, frame-by-frame]
numbers:
  - v: "16 px tile, blues .03-.04 L apart, net +.08 L; scroll 2 px x 8 frames x 100 ms"
    basis: measured
  - v: "per-frame change .11-.28; edges move 1 px at most"
    basis: measured
evidence:
  - look: "top: light net, dark holes 4-8 px; bottom: flat blue with darker 2-4 px cells"
sources: [ref-067]
failure_modes:
  - "A scroll step that does not divide the tile breaks the loop."
---
Scroll the base tile by a step that divides its width; over it redraw the net, holes changing 1 px per frame; keep all water on one 8-frame loop.
