---
id: readability/small-figure-silhouette-first
type: rule
title: Decide a small figure's pose by its silhouette at 1x and separate it from the ground
scope:
  kind: [character, creature]
  view: any
  material: any
  colors: [8, 45]
  size: [8, 87]
  not_for:
  - portraits and busts
topic: [readability, silhouette]
method: [hand-grid]
numbers:
  - v: "value gap to the ground >= 0.09 L"
    basis: target
  - v: "failed test: torso, arms, hat one 24x24 px dark mass"
    basis: measured
evidence:
  - look: "own test, failure: the figure's torso and arms form one mass"
  - look: "four classes told apart by their black outlines alone"
sources: [briefs/the-listener-under-the-ice, briefs/2026-12-02-mangrove-trap, ref-115, ref-057]
failure_modes:
- One dark mass hides the pose.
---
Test the pose as a black 1x silhouette first; open arm-body gaps, redraw merged limbs, separate parts by value.
