---
id: composition/no-exclusion-zones
type: anti-pattern
title: Do not empty a region around the focus; lower its contrast or density instead
scope:
  kind: [scene]
  view: any
  material: any
  colors: [16, 73]
  size: [107, 480]
  not_for:
  - negative space that carries the subject
topic: [detail-density, composition]
method: [index-buffer, procedural]
check: Edges per 16x16 cell; flag cells under 25% of the median that are not a planned plane.
numbers:
  - v: "failed test: no stars inside the light pillar and lowered pines left visible voids"
    basis: measured
evidence:
  - look: "sparse star field with no stars over the light column"
  - look: "right way, specks thin near spikes"
sources: [briefs/the-listener-under-the-ice, briefs/the-listener-under-the-ice, ref-054]
failure_modes:
- Holes in a texture field read as missing art.
---
Keep texture fields (stars, foliage, ripples) continuous across the frame; to calm the area near the focus, lower contrast or density there by a step.
