---
id: form/cloud-light-crescents-low-color
type: rule
title: In a 3-tone cloud, light each lobe with an offset-circle crescent and shade only the base
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [3, 6]
  size: [60, 138]
  not_for:
    - "clouds with 6+ tones (see form/cloud-lobes-offset-crescents)"
topic: [form, shading]
light: [key-top-right]
method: [vector-raster, procedural]
numbers:
  - v: "8-14 circles r 4-9 px on a flat base; largest at 40-50% of width"
    basis: measured
  - v: "crescent 2-4 px thick tapering to 1; base shadow 2-5 px, about 15%"
    basis: measured
evidence:
  - look: "pale crescents 2-4 px on each lobe's top, tapering to 1 px; front lobes overlap rear"
sources: [ref-077]
failure_modes:
  - "Shadow ringing every lobe gives pillows."
---
Light the part of each circle outside a copy shifted 2-3 px away from the light; paint lobes back to front; shadow only the base band and lower notches.
