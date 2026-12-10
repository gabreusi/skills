---
id: palette/ice-ramp-plus-snow-pair
type: rule
title: Ramp ice in 4 steps toward cyan, chroma peaking low; add a separate near-grey snow pair
scope:
  kind: any
  view: any
  material: [ice, snow]
  colors: [8, 16]
  size: [24, 184]
  not_for:
    - ice under warm light, whose lit planes shift to the light's hue
topic: [palette, ramp]
method: [parametric-spec, index-buffer]
numbers:
  - v: "ice L .31/.43/.53/.62, h 255 to 200; C peak .15 at step 2, top about .08"
    basis: measured
  - v: "snow L 1.0 and .84, C under .03; top ice C <= .09, L <= .65"
    basis: guard
evidence:
  - look: "bar top to bottom: white, pale grey, teal, steel blue, royal blue, navy"
sources: [ref-098]
failure_modes:
  - "A saturated top step makes ice glow like neon."
---
Keep the ice ramp and the snow pair apart: ice darkens toward blue and lightens toward a muted teal; snow is white plus one pale grey shared with the clouds.
