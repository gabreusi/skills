---
id: readability/figure-silhouette-in-light-opening
type: rule
title: At night, set the figure as a flat dark shape inside the brightest opening
scope:
  kind: [scene, character]
  view: any
  material: any
  colors: [2, 57]
  size: [30, 111]
  not_for:
    - sprites with no bright field behind
topic: [readability, silhouette, composition]
light: [night, backlight]
method: [vector-raster, hand-grid]
numbers:
  - v: "1 color, 0.25+ L darker than the field; 1-2 px ears or tail name it"
    basis: measured
  - v: "2 inks: a hole in the reflection, rim dots 1-3 px apart"
    basis: measured
evidence:
  - look: "navy girl, black cat on a light-blue window"
  - look: "dark figure hole in a cream reflection"
sources: [ref-007, ref-049, ref-001]
failure_modes:
  - "Interior detail or outlines blur the read."
---
Place the focal figure inside the window, screen or reflection; fill it 1-2 flat colors, unlined; name it by tiny edge features.
