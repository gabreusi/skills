---
id: modular-cutout
title: Animate by moving, rotating or swapping separate drawn parts
status: backed
tool: none
best_for: 'bosses, machines, large creatures, UI pieces: parts that move rigidly'
fails_for: organic deformation (cloth, hair, faces), small sprites where rotation breaks pixels
---
**Pipeline**: split the design into parts with overlap at joints, keep each part on the same grid, move parts by whole pixels (never rotate by arbitrary angles without redrawing), redraw the joint pixels per pose.

**Failure signatures**: rotated parts with broken jaggies (rotsprite artifacts), gaps at joints, mixed pixel sizes.
