---
id: depth/starfield-brightness-as-depth
type: rule
title: Rank a starfield by size and white content; far specks are single dim saturated pixels on a mostly empty field
scope:
  kind: [scene]
  view: any
  material: [sky, emissive]
  colors: [33, 73]
  size: [160, 384]
  not_for:
    - "nebulae (need an area fill this lacks)"
topic: [depth, composition]
light: [emissive, night]
method: [procedural, stamp-cluster]
numbers:
  - v: "far specks blue or red at L .41-.47, below the notan cut"
    basis: measured
  - v: "background 88-93% of pixels; 300-450 specks per 64,000 px"
    basis: target
evidence:
  - look: "one spiked star, mid glow stars, 1-px specks"
sources: [ref-054]
failure_modes:
  - "Uniform scatter or a crowded field loses the depth."
---
Give near objects white cores and spikes, mid ones small stamps, the far layer 1-px specks; vary density by region.
