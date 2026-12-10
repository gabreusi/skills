---
id: texture/facade-window-grid-by-distance
type: rule
title: Draw unlined facades as a window grid on a wall flat; far blocks as faint grid lines only
scope:
  kind: [scene]
  view: [side, perspective]
  material: [building]
  colors: [8, 75]
  size: [40, 384]
  not_for:
    - single buildings as the focal subject
topic: [texture, depth, detail-density]
method: [procedural, vector-raster]
numbers:
  - v: "near: windows 2-3 px on a 4-5 px pitch, lighter cap row, darkest gap row under slabs"
    basis: measured
  - v: "far, at night: 1-px grid lines .05-.15 L above the base, no fills"
    basis: measured
evidence:
  - look: "slate wall, pale window pairs, dark row under each slab"
  - look: "dark teal grid lines on near-black"
sources: [ref-030, ref-050]
failure_modes:
  - "Outlined or high-contrast far windows pull the background forward."
---
Fill each wall flat, cut windows a step lighter in a grid; on far blocks keep only faint lines.
