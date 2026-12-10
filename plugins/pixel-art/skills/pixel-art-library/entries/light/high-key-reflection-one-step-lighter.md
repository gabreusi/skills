---
id: light/high-key-reflection-one-step-lighter
type: rule
title: In a pale haze scene, reflect the bank one step lighter under a white waterline
scope:
  kind: [scene]
  view: [side, front]
  material: [water, building]
  colors: [8, 18]
  size: [214, 480]
  not_for:
    - "dusk, night or saturated water: light/reflection-flip-darken-shift"
topic: [light, depth]
light: [diffuse]
method: [vector-raster, procedural]
numbers:
  - v: "pier #3e485a mirrors as #6b7f8f, #6b7f8f as #a9bec7"
    basis: measured
  - v: "1-px #ffffff waterline; 1-2 px rows shifted 0-3 px"
    basis: measured
evidence:
  - look: "white row y 144; dark piers above, mid-slate broken copies below"
sources: [ref-030]
conflicts:
  - "light/reflection-flip-darken-shift darkens (34+ colors)"
failure_modes:
  - "A darkened mirror punches a hole in a high-key scene."
---
Below a 1-px white waterline, mirror the bank one ramp step lighter, rows shifted 0-3 px.
