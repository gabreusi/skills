---
id: reference-trace
title: Take proportion, pose and light from a reference (owner image, code mannequin, licensed photo), rebuild it on the grid, clean by hand
status: proposal
tool: 'pixel-art/scripts/trace.py (prep, fit, mannequin, score) and pixkit.trace / pixkit.mannequin; the rebuild goes through the raster core (pixkit.raster, weighted dominant vote)'
best_for: human figures of 40 px and up in action poses, animals in motion, hands seen large, specific machines; any element the library has no rule for
fails_for: small sprites under about 32 px (draw by hand); stylised shapes that a realistic reference would pull toward realism; tracing another artist's drawing or pixel art (forbidden)
---
**Sources, in order**: a reference the owner supplies; a pose built in code (the mannequin: capsules with joint angles, rendered with one light; licence-free and consistent across frames); a web photo, 3D render or anatomy reference under public domain, CC0 or CC BY, with the licence checked on its page, the owner asked before the download, and the file kept outside the repo with its source in `sources.md`. Never trace a drawing or pixel art by another artist.

**Pipeline**
1. Crop to the subject; read key points (joints, eyes, a machine's horizon) off a gridded view.
2. Mask: alpha, a border-colour flood, or a polygon read from the grid.
3. Extract 3-5 value bands (L quantiles inside the mask, speckle removed by a mode filter) and, if needed, material parts (k-means on OKLab chroma).
4. Rebuild at the target height at 4-8x and reduce with the raster core; mark the head and hands mandatory so they survive.
5. Snap bands to colour roles (one ramp per material).
6. Clean by hand: silhouette steps, 1-px features (eyes, fingers), outline policy, strays; then score the silhouette against the reference (IoU of the masks, 0.75 or more).

**Failure signatures** (from paint-downscale): noise clusters, blurred silhouette, too many colours, lost highlights, the realistic reference flattening a stylised design, pose drift during cleanup.

**Fingerprints**: believable proportions and foreshortening, light that agrees across parts, a silhouette that reads without colour.

**Combine**: hand-grid for the face, hands and the final cleanup; frame-by-frame with one mannequin pose per key; any setting method around it.
