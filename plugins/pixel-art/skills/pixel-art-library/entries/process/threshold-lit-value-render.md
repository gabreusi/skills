---
id: process/threshold-lit-value-render
type: rule
title: For a 1-bit night scene, hard-threshold a lit grayscale render; no error diffusion
scope:
  kind: [scene]
  view: any
  material: any
  style: [1-bit]
  colors: [2, 3]
  size: [160, 320]
  not_for:
    - frontally lit, colorful or close-up subjects
topic: [process, palette]
light: [night, backlight]
method: [paint-downscale, 3d-prerender]
numbers:
  - v: "threshold near L 0.34-0.5; dithered share under 0.01 in large masses"
    basis: target
  - v: "inks L 0.22 and 0.91, one hue, chroma 0.01-0.03"
    basis: measured
evidence:
  - look: "light trapezoid reflection cut by flat dark masses and a dark figure hole; no dither anywhere"
sources: [ref-001]
failure_modes:
  - "Floyd-Steinberg or ordered conversion fills the light falloff with noise."
---
Render one light source and its reflection in grayscale, cut it at a single threshold into two tinted inks, then clean specks and add hand accents last.
