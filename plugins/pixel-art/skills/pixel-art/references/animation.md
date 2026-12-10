# Animation

## How the spec describes an animation (parametric-spec method, `scripts/pxl.py`)

```yaml
canvas: [32, 32]
pivot: [16, 30]            # point of support (the feet); the same in every frame (VAL-10)
duration: 100              # default ms per frame
loop: true                 # false for attacks and deaths (FMT-08)
hitbox: [11, 6, 12, 25]    # x, y, w, h; written to the sheet JSON
regions: |                 # base frame (also each frame's default)
  ...
frames:
  - duration: 100
    regions: |             # the frame's whole grid (canvas size)
      ...
    materials:             # per-material patch: only the changed fields
      cloak: {ramp: [1, 2, 27, 28], volume: {type: cylinder-y, bounds: [10, 5, 13, 20]}}
    overrides: [[12, 4, 7]]  # added to the top-level overrides; on the same pixel the frame's wins
```
There are no layers and no automatic offsets: every frame that changes shape repeats the whole grid.
For long animations, generate the spec with a short script (Python and PyYAML) that builds the grids
from parts with per-frame offsets and moves the `bounds` with them. The generated spec is the
versioned source; the script is an authoring tool. `scripts/pixelart/geometry.py` (`line`, `iso`) can
be imported there with `sys.path.insert(0, 'scripts')`.
Outputs: `<name>-sheet.png` and `<name>-sheet.json` (Aseprite json-array, pivot in `meta.slices`),
`<name>.gif` (only when durations are multiples of 10 ms), `<name>.apng` (exact ms) and `<name>-frame0.png`.
The pixkit pipeline (`SKILL.md` section 7) animates with per-frame layers instead.

## Rules

- **ANI-01 Key poses first.** Contact, passing and extremes before in-betweens. In pixel art each frame
  is redrawn, not interpolated.
- **ANI-02 Explicit timing.** In ms per frame. One tick at 60 Hz = 16.67 ms; prefer 50/100/150 ms (3, 6
  and 9 ticks). GIF stores hundredths of a second: durations that are not multiples of 10 ms produce no
  GIF (WARN FMT-04); APNG keeps the value.
- **ANI-03 Stable canvas, palette and pivot.** Same size and palette in every frame (VAL-09, ERROR). The
  pivot is fixed; moving it needs `allow_pivot_motion: true` (VAL-10). Move the volumes' `bounds` with
  the body, or the light "boils".
- **ANI-04 The 12 principles in few frames.** Squash and stretch keeping the mass, a short anticipation,
  arcs, secondary action (cape and hair lag one frame), exaggeration. Do not try to show them all.
- **ANI-05 Smear, impact and hitstop.** Smear: one frame, only on the fast path. Impact: the
  highest-contrast pose, held longer (for example 90 ms against 30-50 ms for the others). Hitstop is a
  game pause, not repeated frames in the asset.
- **ANI-06 Sub-pixel.** To suggest motion under 1 px, change edge pixels to a neighbouring ramp step
  (per-frame `overrides`) instead of moving the geometry.
- **ANI-07 Loop without a jump.** The last-to-first transition equals the others. Do not repeat frame 0
  at the end (that makes a pause). Check the preview's contact sheet and the GIF.
- **ANI-08 Starting counts** (low confidence: starting points, not rules):

| action | frames | ms per frame |
|---|---:|---:|
| idle | 2-4 | 100-300 |
| walk | 4-8 | 100-150 |
| run | 4-8 | 50-100 |
| jump | 3-5 | 50-100 on the transitions |
| attack | 3-6 | 33-133 (short anticipation, held impact) |
| hit | 2-3 | 50-100 |
| death | 4-8 | 67-200; `loop: false` |

## Walk cycle (example `walk-cycle.yaml`, 6 frames)
contact -> down (body -1 px) -> passing (body +1 px) -> opposite contact -> down -> passing. The far
leg and boot use the same ramp with a negative `bias`, no new colours. The arm swings against the
front leg.

## Mistakes that cause jitter (REV-06)
- The pivot or the base of the feet moving between frames without intent.
- A volume with automatic `bounds` (the region's box changes with each pose, so the light changes).
- 1-px details that appear and vanish (an eye, a buckle): keep them in every frame.
- Proportions that vary (a head 1 px larger in one frame).
- Dithering on a moving sprite.

The validator detects **none** of these: foot drift, frozen `bounds` or a blinking detail pass with 0
WARN (except an orphan pixel, ALG-12). Check the contact sheet and the GIF. On the frames of any
animation (`out/<n>-f*-1x.png`), `scripts/frames.py flicker` and `drift` measure some of them.

## Hitbox and events
The hitbox is in the JSON (`slices[name=hitbox]`), apart from the silhouette. Game events (the active
damage frame) go in `notes`: the asset does not run them.
