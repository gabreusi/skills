# Playbook: a tileset, top-down, side-scroller or isometric (PixelLab)

An option: only when the user asked for PixelLab (SKILL.md sections 0 and 9). By hand: `tiles-by-hand.md`.
`S`, `PY`, `W`, `T` as in `character-8dir-walk-pixellab.md`. Calls through `pixellab.py fill tileset`.

1. **Mode** (the resolver must answer `pixellab`) and **direction**: in the pixellab block, `lower`, `upper` (top-down), `transition`, each
   one short material phrase ('packed dirt with pebbles', 'short green grass'); `tile_size`,
   `transition_size` (top-down: 0 flat, 0.25 a low bank, 0.5 low walls, 1.0 full walls with 25
   tiles; side-scroller: 0, 0.25, 0.5 of surface layer), `tileset_mode` (standard: 1 generation;
   pro: 15 up to 32 px, 25 above, needs a paid tier), `view` (pro top-down only: match the
   characters' view), `shading`, `detail`. Never write "seamless", "tileset", the view or the size in
   the text: they are the tool's job or its parameters.
2. **Tool**: `create_topdown_tileset` (16 Wang tiles, 25 with full walls), `create_sidescroller_tileset`
   (platform body and surface), `create_isometric_tile` (one tile; `tile_shape` thin, thick or block).
   Chained terrains (ocean, beach, grass): the second set takes `lower_base_tile_id` from the first
   (`T get_topdown_tileset`), so their shared terrain is the same tiles.
3. **Plan**, budget, call, poll (`T get_topdown_tileset` / `get_sidescroller_tileset` /
   `get_isometric_tile`), download the image (`/mcp/tilesets/<id>/image`, `?layout=godot` or
   `wang` for an engine; 423 means still generating) and its metadata JSON; import with
   `pixellab.py import W <png> --as <name>-sheet-1x.png`; log.
4. **Check the seams** before any refine: cut the sheet into tiles with the metadata, tile a 4x4
   test map of each pair of terrains and look at it at 4x; a seam that shows is a PixelLab
   regeneration (another `shape_seed` or `boundary_seed`), never a hand edit of one tile, because
   every tile that shares the edge would need the same edit.
5. **Refine**: consolidation of the whole sheet in one `consolidate.py merge` (one palette for every
   tile), kept as a round (compare before and after; judged in pairs only on request); pixel-level fixes with `patch.py` only inside one tile and away from
   its edges.
6. **Report**: calls, the sheet, the test maps, the resolver's line.
