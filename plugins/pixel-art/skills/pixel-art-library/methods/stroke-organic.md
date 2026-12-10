---
id: stroke-organic
title: Jittered, varying-width polyline strokes for roots, branches and organic contours
status: proposal
tool: 'pixel-art/scripts/pixkit/brush.py (tips round, flat, cluster, line; pressure curves; paint, erase, lock, over; paints roles or height) and gesture.py (arc, flick, strand, scribble, contour, walk, follow); organic.py stroke and branch (oak, pine leader, willow droop) run on the brush; perturb (noisy boundary)'
best_for: roots, branches, vines, cracks, hair strands and organic outlines at 120-400 px scenes
fails_for: man-made forms; tiny sprites where each pixel is placed by hand anyway
---
**Proposal**: no sheet shows the technique as a process; the mangrove test failed without it (owner review: roots read as ellipse outlines).

**Pipeline sketch**: a polyline that turns every 4-8 px with a random walk biased toward a target, a width per segment tapering from base to tip, knots at forks, a flare where it meets the ground; rasterize without anti-aliasing (`skimage.draw` or Bresenham per segment, filled by disc stamps of the segment width); shade with the light side one step lighter; hand-draw the front strokes' contours.

**In pixkit**: `gesture.walk(start, target, turn_every, wander)` is the biased random walk above; `Brush("round", size, size_end, jitter)` tapers it; `Brush("line")` draws 1-px roots, twigs and cracks without doubled corners.

**Evaluation 2026-12-08** (blind pairs, both orders, old tools vs brush and gestures, same brief): the terrain strip with walked top, iso seams and seeded `line`-tip blades won at 128 px and lost at 32 and 64; trees built on `branch` with packed lumps lost at 32, 64 and 128 (wobbly trunk, bubble canopy). Status stays proposal.

**Failure signatures to test against**: even fans from one origin, constant width, smooth curves whose stair steps follow a perfect arc (entries `form/roots-as-jittered-polylines`, `form/no-geometric-primitives-for-organic`).
