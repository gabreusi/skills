---
id: detail-density/darks-on-region-borders
type: rule
title: Gather the darkest ground pixels on region borders, about 3x the interior
scope:
  kind: [tile, scene]
  view: any
  material: [grass, ground, stone]
  colors: [7, 15]
  size: [53, 118]
  not_for:
    - "outlined sprites, whose border is a contour"
topic: [detail-density, texture]
method: [procedural, parametric-spec]
numbers:
  - v: "darkest-tone share 15.4% in a 4-px border band vs 4.4% inside"
    basis: measured
  - v: "border share at least 2x the interior"
    basis: target
evidence:
  - look: "rows 46-50, patch rim: darkest green as 1-2 px notches; rows 52-75 hold few"
sources: [ref-141]
failure_modes:
  - "Even darks read as grit; a straight dark line as an outline."
---
Keep the field interior to base plus or minus one step; spend the darkest step along region borders as 1-2 px notches that break the line.
