---
id: fx/neon-flicker-state-toggle
type: rule
title: Flicker a sign or screen by toggling drawn on and off states with its spill and rims
scope:
  kind: [scene, prop, effect]
  view: any
  material: [emissive]
  motion: [loop, flicker]
  colors: [34, 103]
  size: [96, 609]
  not_for:
    - reflections of other sources
topic: [fx, timing, light]
light: [emissive, night]
method: [palette-animation, frame-by-frame]
numbers:
  - v: "runs of 1-7 frames at 60 ms; a 50% dim frame on about half the switch-offs"
    basis: measured
  - v: "a toggle frame changes 20-30% of the canvas"
    basis: target
  - v: "screen and figure rims on/dim every 120 ms; 2-4 frame glitch"
    basis: measured
evidence:
  - look: "sign on: gold glyph fill inside a teal tube outline"
  - look: "off: dark fill, teal tube lit"
sources: [ref-050, ref-059]
failure_modes:
  - "Toggling the sign but not its spill breaks the light."
---
Draw an off state (dark glass, blank screen); switch it with its spill and cast rims in irregular runs.
