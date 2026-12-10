---
id: form/cloud-lobes-offset-crescents
type: rule
title: Stack a cumulus from uneven round lobes, each with a crescent shadow away from the light
scope:
  kind: [scene]
  view: any
  material: [cloud]
  colors: [7, 15]
  size: [87, 195]
  not_for:
    - "16-px icons: lobes 3-5 px"
topic: [form, shading]
light: [key-top-left]
method: [vector-raster, parametric-spec]
numbers:
  - v: "lobes 4-20 px, size spread at least 3:1, bigger on the lit side"
    basis: measured
  - v: "crescent offset 2-3 px; base band 12-15% of height"
    basis: measured
  - v: "white 25-35% of cloud pixels"
    basis: measured
evidence:
  - look: "white lobes, pale crescents, mid tone in crevices"
sources: [ref-076]
failure_modes:
  - "Shading round every lobe edge gives pillows."
  - "Even gaps, one crescent recipe: see form/cloud-lobes-uneven-and-inside."
conflicts:
  - "Circle unions pass only with 3:1 sizes and stair cleanup (vs form/no-geometric-primitives-for-organic)."
---
Lobes white; each lobe's far crescent light shadow; crevices and a level base band mid shadow; edges cleaned to 1-2-3 runs.
