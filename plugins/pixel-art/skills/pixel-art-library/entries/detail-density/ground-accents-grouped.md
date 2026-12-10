---
id: detail-density/ground-accents-grouped
type: rule
title: Add ground accents last as small flower stamps in 2-3 groups
scope:
  kind: [tile, scene]
  view: any
  material: [grass, flower]
  colors: [5, 19]
  size: [22, 120]
  not_for:
    - even scatter across the whole field
topic: [detail-density, composition]
method: [stamp-cluster, procedural]
numbers:
  - v: "7x7 flower, 3x3 warm center; 4-6 per 80x80 in groups of 2-3"
    basis: measured
  - v: "5-px plus flower, 1-3 per 32x32, at least 8 px apart, under 2% of pixels"
    basis: target
evidence:
  - look: "three cream flowers with yellow centres, grouped on open green"
  - look: "a 3-px pink flower beside a few tufts, the rest open green"
sources: [ref-094, ref-093]
failure_modes:
  - "Evenly spaced flowers look like a stamped pattern."
---
Put the only high-chroma color in small stamped flowers with a contrasting center, lit petals toward the key, varied notches; group them 2-3 with wide gaps, on open base ground.
