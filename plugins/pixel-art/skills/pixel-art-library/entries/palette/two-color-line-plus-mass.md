---
id: palette/two-color-line-plus-mass
type: rule
title: In 2 colors, ink 1-px contours plus 1-3 solid dark masses per element
scope:
  kind: [character, creature, item, icon]
  view: any
  material: any
  style: [1-bit]
  colors: [2, 3]
  size: [29, 64]
  not_for:
    - sprites near 16 px; use a mass silhouette with light interior lines
topic: [palette, outline, cluster]
method: [hand-grid, frame-by-frame]
numbers:
  - v: "ink share 0.25-0.40 (here 0.306); 0 orphans"
    basis: measured
  - v: "duotone #262b44/#c0cbdc, 0.5 L apart, C < 0.05"
    basis: measured
evidence:
  - look: "hair and jaw as solid masses, faces as 1-px lines"
sources: [ref-065]
failure_modes:
  - "Shading everything pushes ink past 0.40 and the read turns muddy."
---
Draw contours as 1-px lines, then fill only 1-3 dark masses per element (hair, under-jaw, far side); use a soft navy and pale grey, not pure black and white.
