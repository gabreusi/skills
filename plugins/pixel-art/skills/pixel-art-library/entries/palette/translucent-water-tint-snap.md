---
id: palette/translucent-water-tint-snap
type: rule
title: Draw shallow water as a tint over finished ground, then snap to a small water ramp
scope:
  kind: [scene, tile]
  view: any
  material: [water]
  colors: [30, 65]
  size: [158, 354]
  not_for:
    - opaque deep water with nothing visible beneath
topic: [palette, fx]
method: [parametric-spec, procedural]
numbers:
  - v: "teal near #5a8876 at 50-60% alpha"
    basis: measured
  - v: "water snapped to 4-6 colors: 4 tints plus 2 caustic colors"
    basis: measured
evidence:
  - look: "block side and grass edge show through, hue shifted"
sources: [ref-029]
failure_modes:
  - "Unsnapped alpha yields hundreds of tints."
---
Finish the ground first, composite a semi-opaque teal over the flooded area so submerged shapes stay readable, then quantize to a fixed water ramp.
