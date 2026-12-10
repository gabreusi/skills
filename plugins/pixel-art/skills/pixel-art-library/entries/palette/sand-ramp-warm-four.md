---
id: palette/sand-ramp-warm-four
type: rule
title: Ramp sand in 4 warm tones, hue rising toward yellow, lightest least saturated
scope:
  kind: [scene, tile, prop]
  view: any
  material: [sand]
  colors: [4, 7]
  size: [32, 259]
  not_for:
    - snow fields, which keep the recipe but take a cool ramp
topic: [palette, ramp]
method: [parametric-spec, index-buffer]
numbers:
  - v: "L .57/.62/.77/.88; h 32, 44, 61, 84; C .06-.11"
    basis: measured
  - v: "4 sand tones per asset at most; shadow hue within 15-35 deg"
    basis: guard
evidence:
  - look: "dune: brick-red shadow, tan body, cream lit face, pale crest line"
sources: [ref-123]
failure_modes:
  - "Blue shadows break the warm logic of desert sand."
---
Share one 4-tone sand ramp across dunes, tiles and props; faces toward the light take the light tone, lee faces the shadow tone, with hard boundaries.
