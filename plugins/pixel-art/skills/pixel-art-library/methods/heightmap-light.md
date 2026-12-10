---
id: heightmap-light
title: Light a drawn heightmap or normal map and quantize into ramps
status: proposal
tool: 'pixel-art/scripts/pixkit/lighting.py: lit layers (material + height, normal, emission, gloss, occlusion, region channels) resolved by one piece.light on the native grid: key, sky, rim, specular budget, cast shadow with contact, horizon occlusion, bounce, point lights, per-ramp quantisation with a clean or toothed terminator, coloured light as ramp variants; exports normal maps; scripts/relight.py estimates normals from finished art and relights it. shade.py: shade_mask for one mask; sdf.py Result.to_channels for true normals'
best_for: relit props, rocks and terrain that must match several light setups
fails_for: small items where band placement is a hand decision; characters
---
**Proposal**: no sheet shows it as a working process; one sheet only notes that a sphere normal map quantized into its ramp would reproduce a round item (parametric fit).

**Pipeline sketch**: hand-draw a coarse height or normal map at native size, light with N·L plus ambient, quantize into the material ramp with offsets so bands do not follow the outline, then hand-place highlights.

**In pixkit (lit layers)**: paint height and material (brush domes, `fields.facet_normals` for faces, `shade.height_dome(profile="round")` for plain masks, sdf channels), set one `piece.light`; the light is resolved after the raster vote on the native grid, so the terminator is decided on the final grid. The darkest step is kept for contact, lone pixels and 1-px slivers are removed per ramp, a coloured light switches to a variant ramp. Routed for soft lumped forms (clouds) at any size; elsewhere an option, and on 16-32 px sprites hand-draw the light.

**Evaluation 2026-12-08** (blind pairs, both orders): clouds built as packed height lumps under one light won at 32, 64 and 128 px against shade_mask clouds; Voronoi-faceted rocks lost at every size to hand-designed planes; a 160x96 lit scene lost on composition.

**Failure signatures**: pillow or concentric bands, overly smooth gradients, the same light on everything.
