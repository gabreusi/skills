---
id: dither/checker-only-at-seams
type: rule
title: In a scene, allow checker only at near-equal sky seams and on small far objects
scope:
  kind: [scene]
  view: any
  material: [sky, foliage]
  colors: [17, 60]
  size: [180, 960]
  not_for:
    - shading inside the focal subject
topic: [dither, texture]
method: [procedural, parametric-spec]
numbers:
  - v: "seams 4-10 px tall between sky steps 0.02 L apart; texture only on objects < 20 px"
    basis: measured
  - v: "2 adjacent sky tints in a 20-40 px band"
    basis: target
  - v: "cloud-band seams: checker strips 1-2 px tall"
    basis: measured
evidence:
  - look: "checker on small mid firs only"
  - look: "a checker band only where the pink sky meets the blue"
sources: [ref-014, ref-023, ref-061]
failure_modes:
  - "Checker in the lit cloud reads as grain."
---
Use checker only where it does a job: blending sky steps about 0.02 L apart, and as texture on small far trees; never in the focal subject.
