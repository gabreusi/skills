---
id: form/blossom-plus-rosette
type: rule
title: Stamp small blossoms as a white center pixel ringed by 4-6 pink pixels, clustered at twig tips
scope:
  kind: [scene, prop]
  view: any
  material: [flower, bark]
  colors: [8, 18]
  size: [2, 4]
  not_for:
    - dense bloom masses, painted as clusters
topic: [form, detail-density]
method: [stamp-cluster, procedural]
numbers:
  - v: "1-px white center, 4-6 pink px in a plus or rosette; 2-5 per twig tip"
    basis: measured
  - v: "branch one flat color with irregular 1:1 to 3:1 steps; blossoms drawn over its edge"
    basis: measured
evidence:
  - look: "pink plus shapes with white centers at twig ends, over a flat violet-grey branch"
sources: [ref-030]
failure_modes:
  - "Blossoms spread evenly along the branch read as spots, not flowers."
---
Draw the branch flat first, then stamp the rosettes only near the tips, a few per tip, letting them overlap the branch edge.
