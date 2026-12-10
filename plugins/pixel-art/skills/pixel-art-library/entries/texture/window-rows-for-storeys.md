---
id: texture/window-rows-for-storeys
type: rule
title: Suggest storeys with 1-2 px windows on every second row, clear of the edges
scope:
  kind: [scene, prop]
  view: [front, side]
  material: [building]
  colors: [5, 10]
  size: [80, 180]
  not_for:
    - buildings near the viewer, which need real window shapes
topic: [texture, detail-density]
method: [procedural, parametric-spec]
numbers:
  - v: "windows 1-2 px wide, 1 px tall, 2-row pitch"
    basis: measured
  - v: "orphans 60-110 per 1000 fg px from windows"
    basis: target
evidence:
  - look: "cyan window columns every 2nd row between the face columns"
sources: [ref-128]
failure_modes:
  - "Uneven pitch or windows on the edge columns read as noise."
---
Place windows as 1-2 px dots in the accent color on every second row, in columns that never touch a tower's dark or lit edge column.
