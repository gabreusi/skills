# Light, volume, shadow and dithering (parametric-spec method)

## Contents
1. The render's light model
2. Volumes
3. Material parameters
4. Cast shadow, rim, specular
5. Recipes per material (MAT-01..13)
6. Dithering

## 1. The light model

For each pixel: `level = ambient*(1-occlusion) + intensity*max(0, N.L) + rim + specular + emission + bias`,
clamped to 0..1. The ramp step is `round(level*(n-1))`. With the defaults (`ambient 0.2`,
`intensity 0.8`) the level lies between 0.2 and 1.0, so the darkest step of a 4-step ramp only shows
with a negative `bias` or `occlusion`, or in the `selout` outline.

Axes: x to the right, y down, z toward the viewer. Default: `direction: [-1, -1, 1.5]` (from the upper
left, slightly from the front).

- **LIT-01 One light per scene.** Keep the light in a file and reference it from every asset:
  `light: {file: scene-light.yaml}`. Scenes refuse sprites with another light (VAL-15, ERROR). Example:
  ```yaml
  direction: [-1, -1, 1.5]
  intensity: 0.8
  ambient: 0.2
  cast_shadow: false
  rim: {direction: [1, -1, 0.2], intensity: 0.2, power: 2}   # optional
  ```

## 2. Volumes (ALG-03, LIT-02)

| volume | use |
|---|---|
| `sphere` | heads, fruit, slime, potions |
| `cylinder-y` | trunks, legs, standing bottles (the normal varies in x) |
| `cylinder-x` | lying logs, horizontal arms (the normal varies in y) |
| `box` | crates in 3/4: light top, dark right face |
| `flat` | planes; `normal: [nx, ny, nz]` tilts the whole plane |
| `heightmap` | hand-written relief: a text of digits 0-9, one per pixel, canvas size. Digit = height in px; use steps of 1-3 between neighbours (larger steps become vertical walls and lose their light) |

Debug with `<name>-light.png` (written by `render`): on the left the continuous light level (black 0,
white >= 1), on the right the result. If two areas have different greys but the same colour, the ramp
is too short or `bias` pushes both to the same step.

`bounds: [x, y, w, h]` fixes the primitive. Without `bounds` it covers the region's box. In an
animation, fix `bounds` and move them with the body, frame by frame (ANI-03), or the light "boils".
Disconnected regions of the same material share one volume; for independent volumes use different
letters and materials.

## 3. Material parameters

```yaml
materials:
  gel: {ramp: [25, 41], volume: {type: sphere, bounds: [0, 4, 16, 14]},
        bias: 0.0, occlusion: 0.0, emission: 0.0, specular: {intensity: 0.3, power: 24}}
```
- `bias` (-1..1): local colour darker or lighter. Limbs on the far side: `bias: -0.25` with the same ramp.
- `occlusion` (0..1) reduces the ambient only, for cavities and contacts (LIT-03). Do not darken the
  whole contour.
- `emission` (0..1): light sources and effects (an explosion's core, magic).
- `specular`: a small highlight on smooth surfaces (LIT-05). Metal and glass: high `power` (24-64). Skin
  and cloth: no specular.

## 4. Cast shadow, rim and bounce

- `cast_shadow: true` ray-marches the height map: high parts shade low ones away from the light
  (LIT-02). It takes longer; use it on scenes and objects with protrusions.
- `rim` (LIT-04) lights edges that face a back light. It needs a reason (sky, magic); do not rim everything.
- Bounce light: one step lighter on the dark side, placed with `overrides`.

## 5. Recipes per material

| ID | material | ramp / volume | tip |
|---|---|---|---|
| MAT-01 | skin | 3-4 warm steps, `sphere` / `cylinder` | no pores; contrast only at eyes and mouth |
| MAT-02 | hair | locks as regions of their own | highlight as one contiguous band, not strand by strand |
| MAT-03 | metal | far-apart ends (dark to near white) | high `specular`, `box` planes |
| MAT-04 | gold | brown -> ochre -> light yellow | small, light reflections |
| MAT-05 | cloth | short ramp, `heightmap` for folds | no hard highlight |
| MAT-06 | leather | `box` / `cylinder`, 3 steps | seams and wear with few `overrides` |
| MAT-07 | wood | volume before grain | grain along the piece, low contrast |
| MAT-08 | stone | `box` / `heightmap` in facets | avoid noisy grey |
| MAT-09 | glass | edges and reflections | binary alpha holes, never partial alpha |
| MAT-10 | water | flat regions, colour cycling | highlights along the current |
| MAT-11 | ice | planes and chosen cracks | snow is another region |
| MAT-12 | foliage | leaf groups as volumes | seeded texture, low density |
| MAT-13 | slime | `sphere`, a local highlight | squash and stretch keeping the mass |

The final indices depend on the palette: choose them with `palette show --sort`.

## 6. Dithering

- **ALG-04 / DTH-01** `dither: bayer2|bayer4` alternates only the two neighbouring steps of the same
  ramp, with a pattern fixed by the canvas coordinate. It mixes no materials and creates no colours.
- **DTH-02** Good for skies, large gradients, 1-bit, CGA and ZX. Bad on small and moving sprites (the
  pattern shimmers). The skill's default is `none`.
- **DTH-03** A manual pattern = `overrides`. Procedural noise = an explicit seed. Never noise that
  differs on every render.
- **DTH-04** Fake transparency (a checker of opaque and transparent pixels) is binary coverage made
  with regions, never partial alpha.
- Scene layers take their own `dither` (`scene.layers[].dither`).
