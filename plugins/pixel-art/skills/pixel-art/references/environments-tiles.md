# Environments, tiles and parallax (parametric-spec method)

## Grid and perspective

- **ENV-01** Choose tile size, character scale and perspective together. 8x8 and 16x16 are common. In
  `strict`, the canvas must align to the profile's tile grid (VAL-07).
- **ENV-05** `view` is a contract. `side` shows the side; `top-down`, the top; `three-quarter`, top and
  front; `isometric` uses 2:1 diagonals (`geometry.iso`, tile width a multiple of 4). Do not mix views in
  a scene.

## Repeating tile (`kind: tile`, `repeat: [x, y]`)

```yaml
kind: tile
canvas: [16, 16]
repeat: [x, y]
outline: none                  # an outline on the canvas edge would create a seam
materials:
  brick: {ramp: [2, 4, 19, 7], volume: {type: heightmap, heightmap: | ...}}   # or flat
```
- The render lights the tile inside a periodic 3x3 copy and crops the centre.
- **VAL-11 (ERROR)** The validator renders 5x5 copies and requires the inner 3x3 to be identical. That
  catches volumes that do not repeat (for example a `sphere` without `bounds`, which covers the whole
  region) and alpha holes on the edge. Use `flat`, `heightmap` or explicit `bounds` inside the tile.
- The preview includes `<name>-tiled3x3.png` (ENV-02).

## Autotile (`kind: tileset`)

```yaml
kind: tileset
canvas: [16, 16]               # tile size (square, a multiple of 4)
tiles:
  scheme: blob47               # or corner16
  material: grass              # top of the terrain
  edge_material: grass_edge    # optional: edge strip (bevel)
  edge_width: 2                # 1-4 px
  height: 3                    # bevel height: top/left edge light, bottom/right edge dark
  texture: {seed: 11, density: 0.05, amplitude: 1.6}   # periodic relief, the same in every tile
  variants: 2                  # variations of the full tile; only the middle changes
  columns: 8
  demo: {size: [14, 9], seed: 4, fill: 0.62}
```
- **ENV-03 / ALG-13** `blob47`: bits N=1, NE=2, E=4, SE=8, S=16, SW=32, W=64, NW=128; a diagonal only counts
  if both neighbouring cardinals exist, which gives 47 masks. `corner16`: terrain on the 4 vertices (NW=1,
  NE=2, SE=4, SW=8), marching-squares style.
- Outputs: `<name>-atlas.png`, `<name>-atlas.json` (mask -> rectangle) and `<name>-demo.png` (a map built
  from the atlas, as a game engine would).
- **VAL-11 (ERROR)** For each of the 256 neighbourhoods (blob) or for random vertices (corner), the tile
  **read back from the PNG** must equal the global render of that world. Equality with the continuous
  render proves there is no seam.
- **ENV-04** Variation without visible repetition: seeded texture, `variants`, calm areas. Do not put a
  strong detail in the centre of every cell.

## Parallax (`kind: scene`)

```yaml
kind: scene
canvas: [160, 96]
light: {file: scene-light.yaml}
materials: {far: {ramp: [22, 20]}, mid: {ramp: [12, 11, 10]}, near: {ramp: [13, 12, 10, 9]}}
scene:
  frames: 16
  scroll: 2                    # px per frame of a layer of speed 1
  layers:                      # back to front
    - {name: sky, generator: gradient, ramp: [16, 18, 19, 20], dither: bayer4, speed: [0, 1]}
    - {name: far, generator: ridge, material: far, base: 50, amplitude: 14, waves: [[2, 1.0], [5, 0.35]], seed: 7, speed: [1, 4], outline: none}
    - {name: near, generator: ridge, material: near, base: 81, amplitude: 2, waves: [[4, 1.0]], flat: 0.6, speed: [1, 1]}
  sprites:
    - {spec: walk-cycle.yaml, at: [48, 81]}   # `at` = position of the pivot; the same light is required
```
- **ENV-07** Speed is a ratio `[num, den]`; offset = `floor(frame*scroll*num/den) mod width`, computed from
  time, with no accumulated rounding. `waves` with integer frequencies make the layer periodic over the
  canvas width. The validator renders at double width and requires exact repetition (VAL-11).
- Layer light and outline are computed with a periodic margin, so the canvas edge does not become a
  silhouette edge.
- **ENV-06 (WARN)** Depth by contrast: far layers have less value contrast and colours pulled toward the
  sky. The validator warns if a farther layer has more contrast than the one in front.
- **VAL-15 (ERROR)** Every sprite of the scene references the same light file (path and hash must match)
  and the same palette.
- Separate gameplay and background: the playable layer has the highest contrast and the most saturated
  colour; the background has less detail.
- Outputs: `<name>.png` (frame 0), `<name>-layer<k>-<name>.png` per layer and `<name>-parallax.gif`.

## Colour cycling (ENV-08)
For water, lava and waterfalls, animate by swapping the indices of the cycling pixels between frames
(a cyclic ramp in each frame's `materials`), without changing the file's palette (VAL-09) or recolouring
the rest. Cyclic ramps are not light ramps: justify ALG-11 when the ramp is not monotonic.
