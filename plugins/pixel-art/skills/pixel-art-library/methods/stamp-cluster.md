---
id: stamp-cluster
title: 'Stamp and cluster brushes: small hand-drawn tufts placed by rule'
status: backed
tool: 'pixel-art/scripts/pixkit/organic.py: blob, lobes, tuft, scatter (blue-noise placements with varied scale); brush.py cluster tip (2-4 px hand-drawn clusters, rotated, no lone pixels) along gesture.scribble; fields.pack for lumps with a size spread'
best_for: grass, leaf tufts inside canopy lobes, flowers, pebbles, foam, star clusters
fails_for: large single forms; rows of identical stamps at a fixed step
---
**Pipeline**: draw 3-6 tuft variants by hand (3-6 px), each lit on the sun side with a shadow pixel beneath; scatter them inside a mask (a canopy lobe, a ground band) with jittered spacing, random variant and flip, denser toward the light edge; vary value by depth layer.

**Failure signatures**: visible repetition of one stamp, even density, stamps crossing the lobe edge so the silhouette turns fuzzy.

**Combine**: inside index-buffer scenes (entry `form/canopy-from-valued-lobes`); with procedural masks for placement.
