---
id: form/no-stamped-repeats
type: anti-pattern
always: true
title: "Never build a mass from one primitive repeated at one size, spacing and shading"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "repeats equal by design (rivets, tiles, rungs)"
topic: [form, cluster]
check: "Flag 3 or more parts of one shape within 15% in size, with equal gaps or the same highlight."
numbers:
  - v: "part sizes spread 3 to 1 or more; gaps as unequal as the sizes"
    basis: target
evidence:
  - look: "failed: a coral of three equal spheres, one highlight each; cloud lobes and smoke puffs as rows of equal balls"
sources: [briefs/2026-12-13-sea-hero-owner-review, briefs/2026-12-10-meadow-new-process]
failure_modes:
  - "Jitter alone is noise: the mass still needs one lit and one shadow side."
---
Give a mass of repeated parts (lobes, puffs, leaves, stones) unequal sizes and gaps, some parts overlapping or inside the outline, and light it as one form before its parts.
