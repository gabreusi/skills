---
id: palette-animation
title: Animate or vary art by palette cycling and swaps on an index buffer
status: backed
tool: none dedicated; trivial on an index buffer (remap indices per frame)
best_for: water shimmer, neon signs, screens, waterfalls, conveyor motion, character color variants
fails_for: motion that changes shape or position
---
**Pipeline**: reserve palette slots for the cycling ramp, paint the area with a repeating index pattern (bands, stripes), rotate the slot colors per frame; for variants, swap whole ramps by role.

**Failure signatures**: cycling a ramp that other areas also use (they flicker), cycles too fast for the eye to read direction.
