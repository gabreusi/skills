# Playbook: a tile or a tileset by hand (manual pipeline)

A repeating tile, an autotile set (a terrain with its edges), an isometric tile or a parallax strip, drawn
by the session. No gate and no judge unless the owner asks (SKILL.md section 4). `S`, `PY`, `W` as in
`icon-by-hand.md`. Spec keys and validator codes: `references/environments-tiles.md`.

1. **Mode and folder** as in `icon-by-hand.md` steps 1-2. Decide together and write in `art-direction.md`:
   the tile size (8, 16, 32), the view (side, top-down, three-quarter or isometric: one for the whole set,
   the same as the characters that will stand on it), the terrains and which pairs of them meet, and the
   palette (a set's locked palette if there is one: `asset-set.md`).
2. **Look up** each material (`lib.py query --kind tile --size <WxH> --material <m>`), and
   `construction.py find` for a subject drawn on a tile (a rock, a stump). Tiles are the ground the
   sprites stand on: keep their contrast and saturation below the sprites', with calm areas.
3. **Pick the route by what is asked:**
   - **One repeating tile** (a floor, a wall, grass): draw it by hand in a buffer that wraps around
     (`Piece(.., kind="tile")`; hand ASCII up to 32 px, the brush above), with no outline on the canvas
     edge. A surface that is a material with relief (bricks, stone) can be a `pxl.py` spec with
     `kind: tile`, `repeat: [x, y]` (`examples/sms-bricks.yaml`): its validator proves the repeat.
   - **An autotile set** (a terrain with edges against another; 47 blob tiles or 16 corner tiles): a
     `pxl.py` spec with `kind: tileset` (`examples/tileset-grass.yaml`). You design the top material, the
     edge strip and the texture; code cuts every mask, and the validator proves each neighbourhood equal
     to the continuous render. It writes the atlas, its JSON and a demo map.
   - **An isometric tile**: 2:1 faces from the `isometric-solids` sheet (`construction.py find "isometric
     block"`) or `draw.iso_box`, the tile width a multiple of 4; the top face carries the material, the
     side faces its darker steps.
   - **A parallax strip**: a `pxl.py` spec with `kind: scene` (`examples/parallax-hills.yaml`).
4. **Look at it repeated, never alone.** A hand tile: `np.tile` it 3x3 into its own render, and `np.roll`
   it by half a tile, then look at 1x and 4x; a spec: `<n>-tiled3x3.png` or `<n>-demo.png`. Two things to
   find: a seam (a line or a value jump at the tile's edge) and a visible repeat (one strong detail that
   draws a grid across the map: move it off-centre, weaken it, or add a variant).
5. **Pairs of terrains**: build a small test map of each pair that meets (the spec's `demo`, or a 4x4 map
   pasted by code) and look at the border at 4x. A seam is fixed in the source and every tile rendered
   again, never by editing one tile's edge: every tile that shares that edge needs the same pixels.
6. **Detectors, as advice**: `check.py out/<n>-1x.png --kind tile`; a spec: `pxl.py validate <spec>`; with
   a hardware style asked for, `pxl.py validate --png .. --style <s> --palette <p>`.
7. **Ship** (`rounds.py snapshot`, `ship`) and **report**: the sheet or atlas and its JSON, the repeated
   and test-map renders, the route taken, and the `report:` line. After the owner has seen it, a fix is a
   patch inside one tile and away from its edges, or a change in the source that renders the whole set again.
