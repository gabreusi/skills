---
id: depth/night-planes-grey-steps-to-sky
type: rule
title: At night under an overcast sky, give each depth plane one flat grey, stepping lighter toward the sky
scope:
  kind: [scene]
  view: any
  material: any
  colors: [12, 25]
  size: [320, 720]
  not_for:
    - "small sprites; daylit scenes (depth/far-layers-near-sky-value)"
topic: [depth, palette]
light: [night, low-light]
method: [vector-raster, parametric-spec]
numbers:
  - v: "4-6 planes, L .22 near to .43-.52 sky in steps of .04-.10; C .01-.03, hue 245-265"
    basis: measured
  - v: "sky in at most 4 flat horizontal bands, no dither"
    basis: guard
evidence:
  - look: "flat grey sky bands, a lighter hill band, darker ground below; black figure over them"
sources: [ref-013]
failure_modes:
  - "Texture or dither in the planes competes with the lights."
---
Block planes back to front as single blue-grey flats, each a small step darker than the one behind; color comes only from lights and rims.
