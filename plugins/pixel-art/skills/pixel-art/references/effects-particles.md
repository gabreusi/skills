# Effects and particles (parametric-spec method)

## Two ways
- **Drawn effect** (`kind: effect`): frames with `regions`, like an animation, using materials with
  `emission` (the effect is its own light source). Best for impacts, slashes and magic with a defined
  form. Example: `examples/md-impact.yaml`.
- **Particle system** (`kind: particles`): seeded emitters. Best for explosions, smoke, sparks, dust,
  rain and snow. Example: `examples/pico8-explosion.yaml`.

## Particle spec

```yaml
kind: particles
canvas: [32, 32]
seed: 42                         # FX-01: same seed, same bytes
particles:
  frames: 12
  durations: [40, 40, 50, 50, 60, 60, 70, 80, 80, 90, 100, 120]   # optional
  emitters:                      # drawn in list order: the first is at the back
    - type: burst                # or stream (rate particles per frame, from start to stop)
      origin: [16, 20]
      count: 10
      start: 1
      speed: [0.8, 1.6]          # px/frame
      angle: [0, 360]            # degrees; 0 = right, -90 = up
      gravity: 0.0               # px/frame^2; negative rises (smoke)
      drag: 0.75                 # multiplies the speed every frame
      life: [3, 5]               # frames
      size: [3.2, 1.6]           # radius at the start -> at the end; < 0.75 = a single pixel
      ramp: [10, 9, 8, 2]        # young -> old (normalised age picks the step)
      lit: true                  # a disc whose side away from the light is one step older/darker
      jitter: 0                  # random shake (px)
```
Positions fall on the integer grid, with no sub-pixels. Alpha is binary. Single particle pixels count as
intentional for ALG-12.

## Rules per effect

- **FX-02 Fire** rises in masses that thin out and separate: `stream` with negative `gravity`, ramp white
  or yellow -> orange -> red -> dark, a readable base.
- **FX-03 Smoke** expands, slows down (`drag` 0.85-0.9) and breaks up; `size` grows, ramp light grey ->
  dark, `lit: true`. Do not dissolve it all into loose pixels at once.
- **FX-04 Explosion in stages**: flash (a short white disc, 1-3 frames, 40 ms) -> fireball (spreading
  puffs) -> fragments and sparks -> smoke that stays (growing durations). Not just one pulsing circle.
- **FX-05 Sparks** with a path: high `speed`, positive `gravity`, `size: [0, 0]`, a ramp that cools.
- **FX-06 Magic**: choose one language of form (rings, diamonds, spirals) and repeat it. Do not mix every
  particle type.
- **FX-07 Impact**: align it to the collision point (`pivot`), short frames with one held impact pose; do
  not hide the target for long.
- **FX-08 Dust**: like smoke, but low, short and in the ground's ramp.
- **FX-09 Rain and snow**: rain with a narrow, tilted `angle` and high speed; slow snow with a small
  `jitter`. Use `stream` for continuous emission.
- **FX-10 Liquids**: source, flow and splash in sync; close the cycle (the periods must fit together).

## A limited palette, no real transparency
- Glow is a light palette colour, never partial alpha (VAL-02).
- For "transparency", alternate coverage (a checker or interleaved pixels) between frames or in space (DTH-04).
- Full-screen flashes tire the eye and hurt the read: prefer brief, local flashes.
- A few well-chosen frames (4-8 for an explosion) are worth more than many similar ones.

## Review
Watch the effect in real time (GIF or APNG), on the game's ground (`background`) and on light and dark
grounds (preview). Check in the contact sheet that each stage has a distinct silhouette.
