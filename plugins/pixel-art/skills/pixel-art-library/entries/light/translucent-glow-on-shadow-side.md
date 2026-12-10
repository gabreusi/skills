---
id: light/translucent-glow-on-shadow-side
type: rule
title: Light a translucent body from inside its shadow side with saturated neighbour-hue steps
scope:
  kind: [item, prop]
  view: any
  material: [water, gem]
  colors: [12, 49]
  size: [12, 66]
  not_for:
    - "opaque rock, wood, foliage: rim only"
topic: [light, palette]
light: [backlight]
method: [parametric-spec, hand-grid]
numbers:
  - v: "water: 1-2 cyans, C about .13, L .74-.79, under 5%"
    basis: measured
  - v: "gem: 2-4 steps 30-60 deg off body hue, L .70-.89"
    basis: measured
  - v: "drop: caustic at the bottom far side, 30% of height"
    basis: measured
evidence:
  - look: "cyan steps sit low in the crystal, opposite its white top"
  - look: "a few saturated cyan clusters inside the dark curl of the wave"
sources: [ref-144, ref-089, ref-143]
failure_modes:
  - "A glow all round reads as a halo, not transmission."
---
Opposite the key, paint a few saturated neighbour-hue steps inside the shadow, lightening toward the edge; optionally one 1-px sparkle.
