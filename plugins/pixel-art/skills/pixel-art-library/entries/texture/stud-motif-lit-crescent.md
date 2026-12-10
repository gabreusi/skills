---
id: texture/stud-motif-lit-crescent
type: rule
title: Stamp seeds or studs every 6-10 px, each with a near-white crescent on lit planes only
scope:
  kind: [item, prop]
  view: any
  material: [fruit]
  colors: [35, 78]
  size: [115, 258]
  not_for:
    - sprites under 32 px
topic: [texture, light]
method: [stamp-cluster, hand-grid]
check: "No exact motif repeats; orphans < 8 per 1000 fg px."
numbers:
  - v: "2-4 px cluster every 6-10 px, staggered, jittered 1-2 px"
    basis: measured
  - v: "3-6 px white crescent away from the light; shadow side a dark tick"
    basis: measured
evidence:
  - look: "ochre 2x3 seeds about 8 px apart, each with a 3-6 px white crescent on the lit face"
sources: [ref-055]
failure_modes:
  - "A uniform grid reads as wallpaper."
---
Stamp small dark clusters in jittered staggered rows; on lit planes add a near-white crescent beside each, on shadow planes only a dark tick.
