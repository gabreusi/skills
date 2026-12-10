---
id: timing/seated-gesture-long-holds
type: rule
title: Act a resting figure with rare gestures - 3 quick in-betweens, a held key, then long rests
scope:
  kind: [character, creature]
  view: any
  material: any
  motion: [idle, emote]
  colors: [16, 163]
  size: [56, 204]
  not_for:
    - "action sprites"
topic: [timing, cycle]
method: [frame-by-frame]
numbers:
  - v: "3-5 in-betweens at 100-150 ms; key held 1-1.5 s"
    basis: measured
  - v: "rests 1.5-4.6 s between gestures"
    basis: measured
evidence:
  - look: "frames 11-14 hand rises to the mouth; 23-25 the same drawings reversed"
sources: [ref-005, ref-006, ref-043]
failure_modes:
  - "Constant motion breaks the calm."
---
Freeze the body; move one hand or the head through 3-5 drawings, hold the key, return (reversed drawings are fine), then rest.
