---
id: light/second-light-rim-on-shadow-edge
type: rule
title: Rim the shadow-side silhouette with 1 px of a saturated hue far from the body's
scope:
  kind: [character, creature, item, prop]
  view: any
  material: any
  colors: [8, 49]
  size: [20, 91]
  not_for:
    - sprites near 16 px
topic: [light, readability]
light: [rim]
method: [parametric-spec, hand-grid]
numbers:
  - v: "rim 2% of a face, 7.6% of a crystal"
    basis: measured
  - v: "hue 60-90 deg off the body (crystal), 160-180 (creature)"
    basis: measured
  - v: "apple 32 px: 2-3 px dashes, 1-px gaps, under highlight L"
    basis: measured
evidence:
  - look: "a saturated green rim, broken in places, beside the jaw in shadow"
  - look: "blue and purple 1-px rims on the edges away from the key"
sources: [ref-099, ref-078, ref-068]
failure_modes:
  - "A rim all round or on the key side flattens it."
---
On edges facing away from the key, swap edge pixels for one saturated hue far from the body's, solid or dashed; break it where hair or leaves cross.
