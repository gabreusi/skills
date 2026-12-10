---
id: cycle/tumble-redrawn-light-fixed
type: rule
title: Tumble a rigid body as 16 redrawn views at even angle steps, with the light fixed to the screen
scope:
  kind: [creature, prop, item]
  view: any
  material: any
  motion: [loop, spin]
  colors: [11, 24]
  size: [36, 79]
  not_for:
    - "flat spins in the picture plane (rotate the sprite)"
topic: [cycle, light]
method: [frame-by-frame, 3d-prerender]
numbers:
  - v: "16 x 80 ms, about 22.5 deg per view, no holds or easing"
    basis: measured
  - v: "area 1792-2191 px, within 10%; center within 4% of canvas"
    basis: measured
evidence:
  - look: "face-down view: left half light, right shadow plus brown rim, as at rest"
sources: [ref-037]
failure_modes:
  - "Light turning with the body; volume swelling between views."
---
Redraw every view; keep the light and shadow planes on the same screen sides and the area steady.
