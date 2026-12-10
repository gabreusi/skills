---
id: light/backlit-glass-light-outline
type: rule
title: Draw glass before a glow as a 1-px pale outline, a dark label and warm liquid low
scope:
  kind: [prop, item]
  view: any
  material: [glass, liquid]
  colors: [73, 163]
  size: [15, 25]
  not_for:
    - "glass with no glow behind"
topic: [light, outline, detail-density]
light: [backlight, emissive]
method: [parametric-spec, procedural]
numbers:
  - v: "outline L about 0.9; liquid 3 warm steps, bottom third"
    basis: measured
  - v: "bottles 6-10 px wide, 15-25 tall; 5+ templates"
    basis: target
evidence:
  - look: "rows 68-93: pale pink 1-px contours on magenta, dark label, orange liquid low"
sources: [ref-005]
failure_modes:
  - "Shaded glass bodies clutter the glow."
---
Let the glow fill the glass: ring it in a pale glow step, add a dark label block and warm liquid at the bottom.
