---
id: light/backlit-crescent-sphere
type: rule
title: Light a backlit planet only as a thin tapering limb crescent; leave the rest at the sky's dark
scope:
  kind: [scene]
  view: any
  material: any
  colors: [19, 46]
  size: [100, 250]
  not_for:
    - spheres under 80 px
topic: [light, form]
light: [backlight, rim]
method: [parametric-spec, hand-grid]
numbers:
  - v: "crescent <= 10% of the radius, 1 px at the horns"
    basis: measured
  - v: "ramp L .43-1.0, hue 269 to 195; night side within .03 L of the sky"
    basis: measured
  - v: "moon: 3-6 px white limb, 30% speckle; glow 3-6 px, 3 colors"
    basis: measured
evidence:
  - look: "190-px disc: cyan-white crescent <= 10 px wide; the rest sky-dark violet"
  - look: "the planet's limb is speckled white inside a grey-violet glow"
sources: [ref-045, ref-038]
failure_modes:
  - "A lifted night side kills the backlight."
---
Light only the limb, outer 1-2 px brightest and stepping down inward; the night side takes the sky's darkest color.
