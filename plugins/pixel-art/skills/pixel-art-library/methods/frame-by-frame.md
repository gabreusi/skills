---
id: frame-by-frame
title: Key poses and in-betweens drawn per frame
status: backed
tool: hand-grid per frame; pxl.py specs carry `frames`, `duration`, `pivot`, `loop` and export sheets, GIF and APNG (anim.py)
best_for: walk, run, attack, hit, jump cycles; hero effects (fire, explosions, smoke puffs); any motion that changes shape
fails_for: long ambient loops of large areas (use palette-animation or procedural)
---
**Pipeline**: plan the cycle (count of drawings, holds in ms), draw the key poses as silhouettes first and check them at 1x, add in-betweens, then shade with the same ramps every frame; preview at real timing and fix popping pixels.

**Failure signatures**: shapes that change volume between frames (boiling), outline pixels that jitter, cycles with a hitch at the loop point, timing measured only in frames instead of ms.

**Combine**: subpixel-recolor for secondary motion; modular-cutout for large mechanical parts; simulation for sparks around a keyed effect.
