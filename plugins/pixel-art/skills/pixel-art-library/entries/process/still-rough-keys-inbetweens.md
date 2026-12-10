---
id: process/still-rough-keys-inbetweens
type: rule
title: Plan an action as still, flat rough, finished keys, then in-betweens
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [attack, loop]
  colors: [8, 19]
  size: [16, 99]
  not_for:
    - "walk and run cycles: key contact and passing poses"
topic: [process, timing]
method: [frame-by-frame, hand-grid]
numbers:
  - v: "rough: 9-12 one-gray silhouettes, prop as a 1-px line, top bob 11 px, feet fixed"
    basis: measured
  - v: "first timing: keys 300 ms, in-betweens 100 ms"
    basis: measured
  - v: "loop: 8 flat drawings x 100 ms"
    basis: measured
evidence:
  - look: "gray figure, 1-px red staff line"
sources: [ref-112, ref-073]
failure_modes:
  - "Linear in-betweens between keys come out mushy."
---
Finish one still, block the whole move as flat one-gray silhouettes and check its box curve, render 3-5 keys, then copy unchanged parts into in-betweens.
