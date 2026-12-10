---
id: palette/single-warm-accent
type: rule
title: Give the focal element the only saturated warm ramp, on a few percent of the pixels
scope:
  kind: [character, creature, scene]
  view: any
  material: any
  colors: [11, 96]
  size: [28, 200]
  not_for:
    - warm-keyed scenes
topic: [palette, composition]
method: [hand-grid, parametric-spec]
numbers:
  - v: "visor ramp of 3-4 warm steps on about 2% of px"
    caveat: "warm_share cutoff and denominator unstated; count accent px over the canvas"
    basis: measured
  - v: "gold accent 4 tones, about 4% of px, <= 6%"
    basis: measured
  - v: "2-4% of px, C >= 0.12"
    basis: target
evidence:
  - look: "red-to-yellow visor amid blue and grey"
  - look: "30-px orange hair on dark blue water"
sources: [ref-115, ref-017, ref-058]
failure_modes:
  - "Several warm accents split the focus."
---
Reserve one saturated warm ramp for the focal element (visor, eye, hair); the rest cool or neutral.
