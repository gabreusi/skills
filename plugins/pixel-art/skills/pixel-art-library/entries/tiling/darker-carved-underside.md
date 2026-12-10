---
id: tiling/darker-carved-underside
type: rule
title: Darken bottom edge tiles and carve 1-3 px lumps into their last row
scope:
  kind: [tile]
  view: [side]
  material: [stone, ground]
  colors: [8, 16]
  size: [16, 32]
  not_for:
    - floating platforms lit from below
topic: [tiling, light]
light: [key-top]
method: [tile-assembly, parametric-spec]
numbers:
  - v: "two lightest steps cut 35-45%, two darkest raised 20-25%"
    basis: measured
evidence:
  - look: "lower boulders lose their light caps; lumpy bottom edge"
sources: [ref-104]
failure_modes:
  - "A bottom row as bright as the fill reads as a cut, not an overhang."
---
On bottom-row tiles, shift pixels from the two lightest ramp steps to the darkest ones and nibble the bottom row into 1-3 px lumps.
