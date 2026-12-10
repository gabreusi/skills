---
id: texture/moss-cap-on-up-planes
type: rule
title: Cap stone with moss on up-facing planes, lit tips on the light edge, rare 1-px flowers
scope:
  kind: [prop]
  view: any
  material: [stone, foliage]
  colors: [14, 31]
  size: [39, 87]
  not_for:
    - "sprites near 24 px: no room"
topic: [texture, detail-density]
light: [key-top-left]
method: [parametric-spec, procedural]
numbers:
  - v: "5 steps, L .45-.71, hue -23 deg toward yellow as it lightens"
    basis: measured
  - v: "1 flower per about 150 moss px"
    basis: measured
evidence:
  - look: "yellow tips on the top-right edge, 1-px flowers"
  - look: "moss on top and left, darker moss low"
sources: [ref-120]
failure_modes:
  - "Moss as blobs or all over hides the planes."
---
Paint moss last over the planes, mainly on up-facing ones, using the step that matches each plane's light; keep single pixels only as tips and flowers.
