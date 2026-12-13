---
id: form/readable-is-not-regular
type: anti-pattern
always: true
title: "A shape that reads is unfinished while parts equal in the real thing are unequal or bent"
scope:
  kind: any
  view: any
  material: any
  colors: [2, 256]
  size: [8, 512]
  not_for:
    - "a subject asked to be broken, bent or worn"
topic: [form, proportion]
check: "On a symmetric subject measure each repeated part; flag one off by over 1 px or 15% that no pose or view explains."
numbers:
  - v: "a starfish: 5 arms of one length, 72 degrees apart, tapering"
    basis: target
evidence:
  - look: "failed: a 14 px starfish, named correctly at 1x, with arms of three lengths, two bent"
sources: [briefs/2026-12-13-sea-hero-owner-review]
failure_modes:
  - "Perfect symmetry on a posed figure is stiff: break it with the pose, not with errors."
---
Get the real thing's construction (count of parts, symmetry, proportions, joins), check the shape against it, and foreshorten the whole shape for the view, never part by part.
