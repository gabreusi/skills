---
id: fx/smear-fade-frame
type: rule
title: "Follow a smear with one fade frame: part of its area, recolored darker"
scope:
  kind: [character, item]
  view: any
  material: any
  motion: [attack]
  colors: [9, 19]
  size: [8, 40]
  not_for:
    - "slow moves that need no smear"
topic: [fx, timing]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "fade keeps 30-60% of the smear area, 0.3-0.6 L darker, hue +40-60 deg"
    basis: measured
  - v: "1 smear + 1 fade frame at 80 ms, then the rest pose"
    basis: measured
evidence:
  - look: "dark-blue and pink chevrons where the smears were"
sources: [ref-108]
failure_modes:
  - "A smear lasting several frames reads as a solid shape."
conflicts:
  - "fx/attack-contact-smear: outlined, same colors, shrinks twice"
---
On the frame after the smear keep a sliver of its area in darker, shifted colors from the blade's ramp, then cut to rest.
