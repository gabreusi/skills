---
id: process/critic-questions
type: rule
title: Ask a blind critic for the story first, then for the known failure classes
scope:
  kind: [scene, character, creature]
  view: any
  material: any
  colors: [2, 64]
  size: [24, 384]
  not_for:
  - tiles and textures with no story moment
topic: [process, readability]
method: [index-buffer, hand-grid]
numbers:
  - v: "blind read missed both story beats (haul in progress, crab escaping); that is the top defect"
    basis: measured
evidence:
  - look: "the image the blind critic misread"
sources: [briefs/2026-12-02-mangrove-trap, briefs/2026-12-02-mangrove-trap]
failure_modes:
- Self-review against the brief passes images whose story does not read.
---
Give a separate critic the 1x and zoomed image only, ask what happens and where the eye goes, then ask about proportions, shapes that look tool-made, framing, and where dither or texture turns into noise; fix a missed story moment first.
