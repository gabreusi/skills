---
id: form/no-geometric-primitives-for-organic
type: anti-pattern
title: Never build organic forms from ellipses, constant-width curves or straight runs
scope:
  kind: [scene, prop, creature]
  view: any
  material: [foliage, bark, cloud]
  colors: [16, 45]
  size: [107, 384]
  not_for:
  - man-made objects (wheels, barrels), where primitives fit
topic: [form]
method: [stroke-organic, stamp-cluster, hand-grid]
check: Fit an ellipse to each organic outline; flag ones that follow it within 1 px all round.
numbers:
  - v: "failed test: roots were quadratic beziers of constant or linear width fanned from one point"
    basis: measured
evidence:
  - look: "roots read as smooth curve outlines, fanned evenly"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap]
failure_modes:
- At 4x the primitive shows and the form looks tool-made.
---
Use primitives only for man-made shapes; build roots, canopies, clouds and halos from jittered strokes, clusters or noise-perturbed outlines (form/canopy-from-valued-lobes, form/roots-as-jittered-polylines).
