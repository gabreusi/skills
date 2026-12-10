---
id: paint-downscale
title: Paint or compose at high resolution, downscale, snap to the palette, clean by hand
status: backed
tool: 'pixel-art/scripts/pixkit: paint a high-res role buffer (Layer scale k) and reduce it with the raster core (dominant vote); trace.mode_filter removes speckle; hand cleanup in an override layer'
best_for: painterly landscapes and atmospheric scenes of 128-640 px with many colors (25-80) and soft light
fails_for: small sprites and items (the downscale blurs highlights and outline policy away); clean graphic styles
---
**Pipeline**: block values large (notan first), paint at 4-8x, downscale with a box filter to the native grid, snap to a fixed palette by color role, then clean: remove orphan pixels, merge near-duplicate colors, redraw silhouettes of key forms and figures by hand.

**Failure signatures**: noise clusters of single pixels, muddy near-duplicate colors, soft blurred silhouettes, highlights lost (downscaling removes the highlight and the outline policy).

**Fingerprints**: painterly clusters of irregular size, many colors with small steps, no outline, noise dithering.

**Combine**: hand-grid for any figure; index-buffer for crisp foreground silhouettes over a painted background.
