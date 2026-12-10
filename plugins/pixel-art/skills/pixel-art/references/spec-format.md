# The spec format (YAML, parametric-spec method, `scripts/pxl.py`)

Unknown fields, values outside their domain, NaN/Inf and indices outside the palette fail with ERROR
VAL-13 or VAL-01 before any render.

## Top-level fields

| field | default | description |
|---|---|---|
| `name` | file name | prefix of the outputs |
| `style` | required | an id in `styles/` (`modern`, `nes`, `gameboy`, `snes`, `mega-drive`, `pico8`, ...) |
| `mode` | `inspired` | `strict` applies the profile's hardware limits |
| `kind` | `sprite` | `sprite`, `effect`, `tile`, `background` (a static one-layer background: validated as a tile, `repeat` not required), `particles`, `tileset`, `scene` |
| `canvas` | required | `[w, h]` in native pixels |
| `palette` | required | an id in `palettes/`, a `.json` file relative to the spec, or a list `['#rrggbb', ...]` |
| `view` | `three-quarter` | `side`, `top-down`, `three-quarter`, `isometric` |
| `light` | global default | inline or `{file: scene-light.yaml}` (recommended; see lighting-shading.md) |
| `regions` | | ASCII grid w x h; `.` = transparent; every other character is a region |
| `legend` | | `{character: material}` |
| `materials` | | `{name: {ramp, volume, bias, occlusion, emission, specular, outline}}` |
| `outline` | `selout` | `none`, `dark` (with `{mode: dark, index: N}`), `selout` |
| `dither` | `none` | `none`, `bayer2`, `bayer4` |
| `overrides` | `[]` | `[[x, y, index], ...]` applied last; index `-1` clears the pixel. In a frame, the frame's are applied **after** the top-level ones (they add up; on the same pixel the frame's wins) |
| `intentional_pixels` | `[]` | `[[x, y]]` intentional isolated highlights (ALG-12) |
| `pivot` | `[w//2, h-1]` | point of support, the same in every frame |
| `duration`, `loop`, `frames`, `allow_pivot_motion`, `hitbox` | 100, true | animation (animation.md) |
| `hardware` | `{}` | `sprites: [{x, y, w, h, palette}]`, `palettes: [[indices]]` (strict, `sprite`/`effect`/`particles` only; ignored for `tile`/`background`/`tileset`/`scene`, where the profile's tile and attribute grid applies) |
| `repeat` | `[]` | `[x]`, `[y]` or `[x, y]` for repeating tiles |
| `particles`, `tiles`, `scene` | | blocks of the specialised kinds |
| `export` | `{mode: P, scale: 1}` | `P` (indexed with transparency) or `RGBA`; scale always 1 |
| `background` | from the profile | the game's ground colour, for the preview and the contrast test |
| `color_budget` | from the profile | colour budget (ALG-10) |
| `review_thresholds` | | `ramp_delta` (0.04), `background_delta` (0.12), `pillow_corr` (0.75) |
| `warnings` | `{}` | `{ID: "a specific justification (>= 12 characters)"}` for remaining WARNs |
| `seed` | 0 | particles and textures |
| `notes` | | free text; record the choices and defaults used |

## Material

```yaml
ramp: [1, 4, 9, 14]          # palette indices, dark -> light (ALG-11)
volume: sphere               # or {type: sphere|cylinder-x|cylinder-y|box|flat|heightmap,
                             #     bounds: [x, y, w, h], normal: [x, y, z], height: n, heightmap: "digits"}
bias: -0.2                   # optional, -1..1
occlusion: 0.3               # optional, 0..1 (ambient only)
emission: 0.5                # optional, 0..1
specular: {intensity: 0.3, power: 24}
outline: false               # optional: this material stays out of the outline (1-2 px details)
```

**Heightmap:** each digit is a height in pixels. The normal comes from the central gradient, so a step
of `h` between neighbours tilts the edge by `h/2` per pixel. Use steps of 1-3: above that the edges are
almost vertical (the side away from the light saturates at the darkest step) and the flat top gets the
same light as before, so heights 4 and 9 look alike. Check in `<name>-light.png`.

## Render order
regions -> normals (volume) -> light (N.L + ambient + rim + specular + emission + bias) -> ramp step ->
dither -> outline -> overrides.

## Outputs of `pxl.py render spec.yaml -o out/`
- Still sprite: `<name>.png`. Animation: `-sheet.png`, `-sheet.json`, `.gif`, `.apng`, `-frame0.png`.
  Tileset: `-atlas.png`, `-atlas.json`, `-demo.png`. Scene: `.png`, `-layer*.png`, `-parallax.gif`.
- Always: `<name>-preview.png` (for review, not a deliverable) and `<name>-report.json` (diagnostics,
  SHA-256 hashes, versions, light).
- With per-pixel light: `<name>-light.png` (frame 0's light level before quantising, beside the result,
  8x). With `repeat`: `<name>-tiled3x3.png`.
- With any ERROR nothing deliverable is written: only `-REJECTED-preview.png` and the report.
- Exit codes: 0 ok, 1 ERROR, 2 unjustified WARN, 3 usage error.

## Validator ids
| ID | sev. | what it checks |
|---|---|---|
| VAL-01 | ERROR | closed palette: every pixel is a palette colour |
| VAL-02 | ERROR | binary alpha (0 or 255) |
| VAL-03 | ERROR | colours per sprite/OBJ (strict) or the profile's total |
| VAL-04 / VAL-05 | ERROR | colours per tile / per attribute area (strict) |
| VAL-06 | ERROR | colours per line or unit (strict) |
| VAL-07 | ERROR | size, alignment and coverage of the hardware units |
| VAL-08 | ERROR | units per scanline; missing `hardware.sprites` |
| VAL-09 / VAL-10 | ERROR | frames with equal canvas and palette / a stable pivot |
| VAL-11 | ERROR | seam of a repeating tile or autotile |
| VAL-12 | ERROR | native 1x grid (no enlargement, no mixels) |
| VAL-13 | ERROR | invalid spec: unknown field, type or domain |
| VAL-14 | ERROR | colour hardware: declared banks, index outside its bank, colour the system cannot show |
| VAL-15 | ERROR | the scene's shared light (file missing or different) |
| ALG-06/07/08 | WARN | jaggies / banding / pillow shading (heuristics) |
| ALG-09/10/11/12 | WARN | ramp and ground contrast / budget / ramp order / orphan pixel |
| ENV-02 / ENV-06 | WARN | seam contract / scene depth |
| FMT-04 | WARN | GIF not written or inexact (durations off 10 ms, under 20 ms) |
