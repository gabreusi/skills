---
id: subpixel-recolor
title: Sub-pixel motion by recoloring edge pixels instead of moving shapes
status: backed
tool: none (recolour pixels inside the existing palette, frame by frame)
best_for: idle loops, breathing, slow floating, hair and cloth lag on sprites of about 24-64 px
fails_for: outline tweening on edges under about 6 px wide (one in-between; value-tween instead); features read by their exact cluster (eyes)
---
**Three techniques (study section 1)**: smearing (stretch ahead, the back catches up), outline tweening (edge row widths creep into the next row over 3-4 frames), value tweening (one pixel walks down a ramp while the next walks up, over about 6 frames, using existing colors).

**Pipeline**: for an idle, start from the finished still (runs and attacks start from rough keys instead). Order, each part separately editable for retiming: (1) body bob, whole pixels on the keys only (10 frames x 100 ms, keys 1 and 6, feet pulled back to the floor); (2) main masses with delay, anchor to tip (blade tip 1 frame late going down, 2 going up, pivoting on the grip); (3) joint bulges (knee column 2 px a frame early, 3 px on the key); (4) light materials (hood: top outline tween, back smear, bulge running down); (5) colour shifts on a few edges; (6) detached cloth last. Leave the 2 frames before each key as near-holds.

**Colours**: every in-between is an existing palette entry: inside a material its middle step; on a background edge the next darker ramp step, then the darkest neutral.

**Failure signatures**: too much value tweening turns crisp art into blurry anti-aliasing (keep to about 1-8 tween px a frame on a 60 px figure); tweening or smearing eyes changes the expression; a ramp with under 2 in-betweens gives a crossfade, not motion; an outline tween whose area swings over about 2% reads as breathing; a joint column added in one frame jars.

**Check**: per part, the luminance-weighted centroid of a 1 px move over n in-betweens should advance in one direction by 1/(n+1) to 0.5 px a frame (disc 6.50, 6.89, 7.22, 7.50), apart from a deliberate overshoot of 0.05-0.2 px on soft parts.
