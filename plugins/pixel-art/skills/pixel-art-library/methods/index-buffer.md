---
id: index-buffer
title: Draw into a numpy index buffer with masks, unanti-aliased polygons and hand-placed accents
status: backed
tool: 'pixel-art/scripts/pixkit (draw.py masks and polygons without AA, ramp_bands with ragged seams, Layer/Piece compose of colour roles); earlier hand-written examples: briefs/2026-12-02-mangrove-trap/out/gen.py, briefs/the-listener-under-the-ice/out/gen.py'
best_for: scenes and backgrounds from about 120 px up, with a main figure pasted in as a hand-grid sprite
fails_for: organic forms built from its primitives (ellipses, constant-width curves); figures built from polygons
---
**Pipeline**
1. Name palette roles (sky ramp, ground ramp, foliage ramp, emissive) and check them by OKLab L before drawing (light pools lighter than their ground).
2. Allocate `idx = np.zeros((H, W), uint8)`; paint back to front: sky bands, far layers, mid layers, ground, subject, foreground.
3. Use boolean masks for regions and per-mask ramps; place band seams with jitter instead of Bayer dither.
4. Paste the hand-grid main figure; then hand-place accents (highlights, sparks) by coordinate.
5. Render 1x and 4x after each layer; run the anti-pattern checks (voids, repeated silhouettes, stray pixels, pools darker than ground).

**Failure signatures (both tests)**: primitives visible at 4x (ellipse sun, bezier roots), the figure drawn with polygons (legs too long, arms unreadable), exclusion zones that leave voids, global dither turning gradients into noise, emissive colors on non-sources.

**Fingerprints**: exact masks and coordinates in the code; flat bands with ragged seams; layers in value steps.

**Combine**: hand-grid for the subject; stroke-organic and stamp-cluster for trees and roots; procedural for star fields and water; simulation or frame-by-frame for fire.
