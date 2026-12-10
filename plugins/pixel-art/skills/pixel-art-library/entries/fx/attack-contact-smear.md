---
id: fx/attack-contact-smear
type: rule
title: Draw a melee strike as one solid outlined crescent, then shrink it about 3x per frame
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [attack]
  colors: [7, 25]
  size: [24, 64]
  not_for:
    - "16 px bites: smear 1.0x the box"
    - "thrusts"
topic: [fx, timing]
method: [frame-by-frame, vector-raster]
numbers:
  - v: "47x44 on a 39x31 sprite; area 498, 153, 39 px"
    basis: measured
  - v: "100 px (20% of body), under 10 by frame 3"
    basis: measured
evidence:
  - look: "white crescent, lilac inner band, outlined"
  - look: "flat pale-blue smear, black lower edge"
sources: [ref-136, ref-069]
failure_modes:
  - "A translucent or fading smear reads as a glitch."
---
On contact draw the swing arc as one opaque crescent (light outside, darker inner band, outlined); then cut it to a third per frame, twice.
