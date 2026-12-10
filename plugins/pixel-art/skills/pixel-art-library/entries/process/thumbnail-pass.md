---
id: process/thumbnail-pass
type: rule
title: 'Thumbnail pass: test value plan, crop, silhouette and proportions at 1x before detail'
scope:
  kind: [scene, character]
  view: any
  material: any
  colors: [8, 64]
  size: [24, 384]
  not_for:
  - single small items under 32 px, where the sprite is its own thumbnail
topic: [process, composition, readability]
method: [index-buffer, hand-grid]
numbers:
  - v: "checks: notan and light motivation; subject share with 2-3 crops; isolated black silhouette of the main figure; head count"
    basis: target
evidence:
  - look: "two grey value thumbnails compared side by side before any drawing"
sources: [briefs/2026-12-02-mangrove-trap, briefs/the-listener-under-the-ice]
failure_modes:
- Framing fixed at the thumbnail and never questioned; numbers pass while the image is weak.
---
Render a 1x value thumbnail first and revise any decision that fails on screen: compare 2-3 crops, read the main figure as a black silhouette, count heads, and check that every lit area has a source.
