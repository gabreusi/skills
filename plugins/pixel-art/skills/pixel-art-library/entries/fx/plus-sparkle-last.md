---
id: fx/plus-sparkle-last
type: rule
title: Add up to 3 plus-shaped sparkles outside the silhouette as the last layer
scope:
  kind: [item, prop]
  view: any
  material: [gem, glass, liquid, fruit]
  colors: [10, 49]
  size: [21, 91]
  not_for:
    - matte objects with no specular
topic: [fx, light]
method: [hand-grid, parametric-spec]
numbers:
  - v: "white core, 1-px cyan arms; 3 sparkles at most"
    basis: measured
  - v: "halo 2 tones, 0.03-0.06 L above the background"
    basis: measured
  - v: "potion: 3 crosses 3-7 px, in the last pass"
    basis: measured
evidence:
  - look: "two plus sparkles, white cores, cyan and magenta tips"
sources: [ref-078, ref-114, ref-068]
failure_modes:
  - "Sparkles on the body or in numbers read as noise."
---
After everything else, set 1-3 sparkles beside the object: a white core 1-3 px long per arm, tipped with an accent pixel (cool on gems, gold on the potion); a faint 2-tone halo may sit behind.
