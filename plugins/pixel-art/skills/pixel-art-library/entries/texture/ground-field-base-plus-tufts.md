---
id: texture/ground-field-base-plus-tufts
type: rule
title: Keep a top-down ground mostly one base color with footed tufts
scope:
  kind: [tile, scene]
  view: [top-down, three-quarter]
  material: [grass, ground]
  colors: [7, 19]
  size: [53, 141]
  not_for:
    - side-view grass caps
topic: [texture, detail-density, cluster]
light: [key-top-left]
method: [procedural, stamp-cluster]
numbers:
  - v: "base 67.5% of field (86% quiet); 69% (ref-137)"
    basis: measured
  - v: "tuft 2-6 px base+1, 1-2 foot px base-1; 1 per 40-60 px2"
    basis: measured
evidence:
  - look: "rows 12-39: olive field, tufts 6-12 px apart, dark feet"
  - look: "olive ground, tufts and flowers 10+ px apart"
sources: [ref-141, ref-137]
failure_modes:
  - "Even or stamped scatter reads as noise."
---
Fill with one base color; add tufts as lighter clusters on darker foot pixels, spaced unevenly; no lone specks.
