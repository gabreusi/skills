---
id: detail-density/budget-follows-focus
type: rule
title: Spend colors and texture on the focal plane; keep far planes flat
scope:
  kind: [scene]
  view: any
  material: any
  colors: [13, 49]
  size: [64, 405]
  not_for:
    - a single sprite on plain ground
topic: [detail-density, depth, composition]
method: [vector-raster, procedural]
numbers:
  - v: "far planes 1-2 flat colors; near grass 4 in 1-3 px clumps; focal prop 5"
    basis: measured
  - v: "cumulus 6 colors, sky 3, front firs 1"
    basis: measured
  - v: "castle 28 colors, mountain 11"
    basis: measured
evidence:
  - look: "flat hill, 2-tone mid firs, flat front firs"
sources: [ref-111, ref-014, ref-027]
failure_modes:
  - "Even texture everywhere leaves no focal point."
---
Far planes: 1-2 flat colors, no texture or outline; mid planes: small clumps; focal subject: full ramp. A near backlit silhouette may stay flat; focus sets the budget, not nearness.
