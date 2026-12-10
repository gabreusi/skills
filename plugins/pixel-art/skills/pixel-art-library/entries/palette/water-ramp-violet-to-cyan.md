---
id: palette/water-ramp-violet-to-cyan
type: rule
title: Ramp water from violet-navy darks to cyan lights, chroma peaking in the mid-darks
scope:
  kind: any
  view: any
  material: [water]
  colors: [12, 30]
  size: [18, 66]
  not_for:
    - "fire: the hue runs the other way"
topic: [palette, ramp]
method: [parametric-spec, index-buffer]
numbers:
  - v: "9-12 steps, L .17-.89, hue 265 to 190 dark to light"
    basis: measured
  - v: "C .15-.16 at L .35-.47, .07 in the lights; drop: 265 to 200, C .15-.19 mids"
    basis: measured
  - v: "lightest hue at least 185; steps at least .06 L apart"
    basis: guard
evidence:
  - look: "navy line, royal-blue shadow, cyan-white crest"
sources: [ref-144, ref-143]
failure_modes:
  - "Fixed hue steps push the lights green."
---
Build water as one ramp: darkest and outline violet-navy, mids saturated blue, lights cyan; the same ramp feeds shadow, outline and foam rim.
