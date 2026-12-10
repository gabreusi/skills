---
id: form/square-cluster-canopy
type: rule
title: Stamp a stylized canopy from 3x3 and 4x4 squares with sky holes, lit squares on the light side
scope:
  kind: [scene, prop]
  view: any
  material: [foliage]
  colors: [43, 96]
  size: [171, 384]
  not_for:
    - naturalistic canopies (form/canopy-from-valued-lobes)
topic: [form, texture]
light: [key-top-right]
method: [stamp-cluster, procedural]
check: "60%+ of lightest-green px inside 3x3 or 4x4 blocks."
numbers:
  - v: "5-step ramp L .37-.84, hue +35 deg to yellow in the lights"
    basis: measured
  - v: "1-3 single-pixel accents per 100 px"
    basis: target
evidence:
  - look: "canopy of 3x3 and 4x4 lime squares over 2 mid greens and grey-teal, dark brown 2-px branches, blue sky holes 2-6 px wide"
sources: [ref-058]
failure_modes:
  - "1-px leaf noise reads as static."
---
Stamp the crown with 3-4 px squares in several greens, lightest only on the lit side, leave sky holes for closure, then add a few single-pixel accents.
