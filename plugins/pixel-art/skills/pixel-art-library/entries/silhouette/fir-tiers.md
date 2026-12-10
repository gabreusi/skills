---
id: silhouette/fir-tiers
type: rule
title: Build a conifer silhouette from a spine and drooping, jittered branch tiers
scope:
  kind: [scene, prop]
  view: [side, perspective]
  material: [foliage]
  colors: [17, 37]
  size: [89, 199]
  not_for:
    - broadleaf canopies
    - lit hero trees that need shading
topic: [silhouette, form]
light: [backlight]
method: [procedural]
numbers:
  - v: "spine 1-2 px; tiers every 2-4 px, 1-2 px thick, drooping 2:1 to 3:1; half-width grows to 0.3 x height; jitter 2 px"
    basis: measured
evidence:
  - look: "tiers lengthen downward, sky holes between them"
sources: [ref-014]
failure_modes:
  - "Even tier spacing reads as a ladder."
---
Grow tiers down a thin spine, each a short drooping line longer than the one above; jitter their lengths, leave sky holes between them, and top the tree with a 1-px spire and a tiny cross tier.
