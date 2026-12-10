---
id: procedural
title: Generate content from noise, tiles, L-systems or rules
status: backed
tool: 'pixel-art/scripts/pixkit/noise.py: value and fractal noise, poisson points; draw.ramp_bands for banded fields'
best_for: star fields, skies, water and grass textures, skylines, parallax background layers, tileable ground
fails_for: subjects and focal objects; any form that must look designed; one primitive repeated (stamp rows)
---
**Pipeline**: define the rule (noise thresholds into ramp steps, skyline height walk, cluster scatter with minimum spacing), seed it, render, then break regularity: vary size, shape and layer, and hand-edit the few instances near the focus.

**Failure signatures**: one primitive at a fixed rhythm (entry `depth/vary-repeated-background-shapes`), uniform density with no focal gradient, voids left by masks (entry `composition/no-exclusion-zones`), noise read as dirt.

**Combine**: index-buffer as the canvas; stamp-cluster for foliage; tile-assembly for repeating ground.
