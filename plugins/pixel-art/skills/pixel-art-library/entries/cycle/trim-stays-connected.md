---
id: cycle/trim-stays-connected
type: rule
title: Keep trim and accent bands unbroken and equal in width in every drawing of a cycle
scope:
  kind: [character]
  view: any
  material: [cloth]
  colors: [11, 24]
  size: [22, 48]
  motion: [walk]
  not_for:
    - particle effects that break up by design
topic: [cycle, cluster]
method: [frame-by-frame]
numbers:
  - v: "7 drawings at 100 ms; trim one connected 1-2 px band (checked in f0 and f3)"
    basis: measured
evidence:
  - look: "orange trim continuous on both cloaks"
sources: [ref-087]
failure_modes:
  - "Trim that breaks or changes width between drawings flickers."
---
Bend the trim with the cloth but keep its width and continuity; test that the trim color forms one connected piece per frame.
