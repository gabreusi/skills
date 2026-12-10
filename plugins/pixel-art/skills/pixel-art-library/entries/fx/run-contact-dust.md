---
id: fx/run-contact-dust
type: rule
title: Mark push-off and contact with small warm dust clusters that fade in 3-4 frames
scope:
  kind: [effect, character]
  view: [side]
  material: any
  motion: [run]
  colors: [4, 10]
  size: [16, 64]
  not_for:
    - motion without ground contact (flight, swim)
topic: [fx, timing]
method: [frame-by-frame]
numbers:
  - v: "about 35 dust px at push-off, 8 at contact; 2-4 px clusters; 1 warm color"
    basis: measured
  - v: "dash: 1-2 px muted dots at takeoff and brake"
    basis: measured
evidence:
  - look: "peach 2-4 px clusters behind the rear foot"
  - look: "brake pose: small rust dots of dust on both sides of the runner"
sources: [ref-121, ref-132]
failure_modes:
  - "Without a contact cue the runner floats."
---
Spawn a few small warm clusters behind the rear foot at push-off and a smaller puff at the contact foot; shrink each to nothing in 3-4 frames.
