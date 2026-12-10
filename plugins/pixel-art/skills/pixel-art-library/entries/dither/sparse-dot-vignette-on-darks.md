---
id: dither/sparse-dot-vignette-on-darks
type: rule
title: Darken a large dark plane toward an edge with dots of the next darker color, 0 to 50% over 20-40 px
scope:
  kind: [scene]
  view: any
  material: any
  colors: [7, 15]
  size: [134, 300]
  not_for:
    - "sky, sea and floor centers, which stay flat"
topic: [dither, depth]
light: [backlight]
method: [procedural, parametric-spec]
numbers:
  - v: "colors under 0.08 L apart; density 0 to 50% over 20-40 px"
    basis: measured
  - v: "2-4 px checker band where warm floor meets a neutral dark"
    basis: measured
evidence:
  - look: "left wall: sparse dark dots thicken to a full checker at cols 0-10"
sources: [ref-051]
failure_modes:
  - "A dither pass over everything turns flats to grain."
---
Mask only the dark planes and material borders; scatter the darker color in a loose ordered pattern whose density climbs toward the frame or occluding edge.
