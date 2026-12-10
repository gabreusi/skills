---
id: tile-assembly
title: Build tiles and autotile sets, then assemble maps and parallax layers
status: backed
tool: pxl.py `tiles` (blob47 and corner16 autotile sets rendered with the scene light)
best_for: platformer and top-down terrain, walls, repeating backgrounds
fails_for: focal props and figures; terrain without a grid
---
**Pipeline**: design the base tile seamless (test it tiled 3x3), make edge and corner variants (blob47 needs 47, corner16 needs 16), add 2-4 decoration variants placed by rule to hide the grid.

**Failure signatures**: visible grid rhythm, seams at tile borders, edge variants lit from a different direction than the base.
