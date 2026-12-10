---
id: spacing/edge-fade-half-pixel
type: rule
title: Imply a half-pixel move by stepping the edge column down the object's own ramp
scope:
  kind: any
  view: any
  material: any
  motion: [sub-pixel, idle]
  colors: [6, 73]
  size: [35, 90]
  not_for:
    - "ramps under 3 steps (8x8 sprites)"
topic: [spacing, aa]
method: [subpixel-recolor]
numbers:
  - v: "edge column: mid step, then dark step, 1 frame each"
    basis: measured
  - v: "100 ms per fade frame; end states held 400-500 ms"
    basis: measured
  - v: "edge on bg: bg, darkest blue, dark, mid; 1-8 px a frame"
    basis: measured
evidence:
  - look: "cyan box in 5 states; edge columns go mid blue, dark blue, then the box sits 1 px over"
sources: [ref-134, ref-149]
failure_modes:
  - "Background colors in the fade make a halo."
---
Recolor only the edge column toward the next darker ramp step for one frame per step, then move the shape the whole pixel; on a background edge end on the darkest neutral. Never resample.
