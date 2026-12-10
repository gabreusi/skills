---
id: outline/line-built-objects-not-figures
type: rule
title: In a night interior, line built furniture in 1-px black and leave people and soft goods unlined
scope:
  kind: [scene, prop]
  view: any
  material: [wood, metal, cloth, skin]
  colors: [26, 57]
  size: [133, 300]
  not_for:
    - action sprites
topic: [outline, readability]
method: [vector-raster, parametric-spec]
conflicts:
  - "outline/actors-only-not-background lines the actors"
numbers:
  - v: "1-px black on shelves and TV; 2 px on thin metal arms"
    basis: measured
  - v: "shelf lines in 11-12 px runs per 1-px drop"
    basis: measured
evidence:
  - look: "1-px black lines draw the shelf; the books on it have none"
sources: [ref-049]
failure_modes:
  - "Uniform outlines make the figures read as stickers."
---
Line rigid furniture in black, then fill; part figures and books by value alone.
