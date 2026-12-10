---
id: form/roots-as-jittered-polylines
type: rule
title: Draw roots and branches as jittered polylines with varying width, knots and flared bases
scope:
  kind: [scene, prop]
  view: any
  material: [bark, foliage]
  colors: [4, 45]
  size: [73, 384]
  not_for:
  - stylized flat trees made of one silhouette
topic: [form]
method: [stroke-organic, hand-grid]
numbers:
  - v: "change direction every 4-8 px; width varies per segment"
    basis: target
  - v: "fewer roots, clustered, asymmetric forks"
    basis: target
evidence:
  - look: "the failed version: even fan of smooth arcs"
  - look: "right way: the base flares from 9 to 44 px and the roots taper out"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap, ref-139]
failure_modes:
- Constant width and one origin point give a fan of identical arcs.
---
Trace each root or branch as a polyline, width set per segment (thick base, knots at forks), flared into the ground, forked unevenly; hand-draw front roots, merge back roots into one dark mass.
