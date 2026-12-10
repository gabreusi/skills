---
id: simulation
title: Particles and cellular rules for fire, smoke, sparks, water and sand
status: backed
tool: 'pxl.py `particles` (seeded emitters, age to ramp step, grid-snapped); cellular automata: none'
best_for: sparks, embers, debris, rain, dust; looping fire and smoke textures for backgrounds
fails_for: 'hero effects that need designed shapes per frame (a key fire, an explosion): use frame-by-frame'
---
**Pipeline (particles)**: emitter position and rate, per-particle velocity and lifetime, age mapped to ramp steps (bright to dark), positions snapped to the grid each frame, loop by making the last frame's state match the first (or by cross-fading the emitter phase).

**Cellular rules (proposal, no sheet)**: classic fire spread (each cell takes the cooled average of the cells below), smoke as advected density thresholded into 2-3 steps, falling sand. Threshold into the palette ramp, never blend.

**Failure signatures**: noise that never forms readable shapes, particles that blink single pixels on and off, loops with a visible seam.
