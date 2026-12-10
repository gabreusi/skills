---
id: palette/background-from-figure-ramp
type: rule
title: Take a character's background color from a ramp the figure already uses
scope:
  kind: [character]
  view: any
  material: any
  colors: [19, 69]
  size: [105, 300]
  not_for:
    - scenes with their own sky and ground ramps
topic: [palette, readability]
method: [hand-grid, index-buffer]
numbers:
  - v: "head mass differs from the ground by at least 0.08 L"
    basis: guard
  - v: "red ground about 10% of px, reused on one jewel"
    basis: measured
evidence:
  - look: "scarf mid-tone is the background blue"
  - look: "red jewel in the ground's red"
sources: [ref-002, ref-024]
failure_modes:
  - "Dark hair on a same-ramp dark ground vanishes."
---
Pick the ground from a costume ramp and reuse it one step below that element's light, or reuse a saturated ground on one small object; check the head still separates by value.
