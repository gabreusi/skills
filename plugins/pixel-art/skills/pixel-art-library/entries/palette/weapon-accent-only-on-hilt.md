---
id: palette/weapon-accent-only-on-hilt
type: rule
title: Keep a weapon's blade in neutral steel; put every saturated hue in the hilt
scope:
  kind: [item]
  view: any
  material: [metal]
  colors: [9, 19]
  size: [105, 235]
  not_for:
    - "magic or glowing blades"
topic: [palette, detail-density]
method: [parametric-spec, hand-grid]
numbers:
  - v: "blade chroma under 0.03 but the top light; at most 5 colors"
    basis: guard
  - v: "hilt accents 20-22% of px (rapier 433/2124, katana 400/1786)"
    basis: measured
evidence:
  - look: "gray blade; red-maroon wrap, orange guard, dark pommel dots all in the hilt"
sources: [ref-135]
failure_modes:
  - "A hilt with as many colors as the blade splits the read."
---
Shade the blade from one 5-gray ramp; keep grip, guard and pommel as the only saturated parts.
