---
id: depth/far-layers-near-sky-value
type: rule
title: Keep far layers in 2-3 unlined colors near a light sky's value
scope:
  kind: [scene]
  view: [front, side]
  material: any
  colors: [3, 60]
  size: [61, 960]
  not_for:
    - night scenes
topic: [depth, palette]
light: [diffuse]
method: [parametric-spec, procedural]
numbers:
  - v: "cloud gap to sky .04 L far, .19 near"
    basis: measured
  - v: "far 3 colors L .45-.58, sky .65-.70"
    basis: measured
  - v: "sky L .85-.90, far .68-.75"
    basis: measured
evidence:
  - look: "3 unlined slate tones, grey sky"
  - look: "far banks near the sky's blue"
sources: [ref-077, ref-075, ref-061]
failure_modes:
  - "Far outlines jump forward."
conflicts:
  - "depth/plane-steps-daylit keeps far planes darkest"
---
Paint far layers in 2-3 flat colors near the sky's value; each nearer layer a step further off.
