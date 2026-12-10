# Playbook: several assets that must match (characters, objects, tiles of one video or game)

Drawn by hand, one after another, under one art direction and one palette. The PixelLab variant is the last
part. `S`, `PY`, `W` as in `icon-by-hand.md`.

1. **One art direction for the set**: `W/art-direction.md` holds what every asset shares (the view, the
   light direction, the outline, the level of detail, the pixel size) and one short block per asset. The
   set's sizes follow one scale (a knight of 48 px, his lantern 12-16 px in the same pixel size). One work
   folder for the set (`work.py new "<set name>"`), one sub-folder per asset (`W/<asset>/` with its own
   `make.py`); each asset is shipped from its sub-folder and exported under the sub-folder's name.
2. **List the set and its order** in `W/state.md`, the asset that carries most of the look first (the hero,
   the main terrain). Show the list to the user before drawing when the set is large.
3. **Make the first asset** with its own playbook and let the user see it before the rest: the set
   inherits its manner. Once accepted, it can be stored as an exemplar for the others (`exemplar.py add`).
4. **Lock its palette**: `consolidate.py lock <its 1x files> --out .pixel-art/palettes/<set>.json` (it merges
   only colours the eye cannot tell apart). A locked palette is opt-in: use it when the set must match
   exactly (one video, one scene, one game screen).
5. **Later assets** take their colours from the lock: in each `make.py`,
   `roles.snap(json.load(open(<palette>))["colors"])` and read the L drift lines it returns; sprites keep
   one rule block (`max_colors`, `stray`, the outline colour). A colour the palette lacks is added to the
   lock, never approximated on a face. Each asset is drawn whole with its own playbook; to draw several at
   once, one `pixel-art-maker` per asset (SKILL.md section 6), each given the set's art direction and palette.
6. **Check the set**: `frames.py drift <every asset's 1x> --ref <the first asset>` (no colour outside the
   palette), then every asset side by side at one scale (`view.py --sheet <the 1x files> --out W/set-4x.png`):
   do the outline, the lit side, the level of detail and the sizes agree? Fix the one that differs, in its
   own `make.py`.
7. **Report**: per asset its files and playbook, the palette file, the drift numbers, the `report:` line.
   After the user has seen the set, fixes are patches made with the set's colours (`patch.py dump --palette`).

## With PixelLab (only when the user asked for it; SKILL.md section 9)
`T` and the call routine as in `character-8dir-walk-pixellab.md`. Steps 3, 4 and 6 apply unchanged; in place of the others:
- **Direction and plan**: the art direction carries a pixellab block whose `common` holds what every asset
  shares and one sub-block per asset; the whole set goes into one `W/plan.yaml`, shown against the call cap
  before the first call.
- **Later assets**: pass the palette to PixelLab where the tool takes one (`palette` with `palette_name` on
  Pro Flash, 8-direction objects, pro tilesets; `color_image_url` on pixflux;
  `use_color_palette_from_reference` on character states), or map after import: `consolidate.py map <img>
  --palette .pixel-art/palettes/<set>.json`. `map` lists the colours that moved far: a far move means the
  palette lacks that colour, so add it to the lock rather than accept a wrong colour on a face. Look at
  faces and hands at 32x after any map.
- **Style across characters**: Pro tools copy a style (`style_character_id`, `style_object_id`); v3
  characters share a look through the same description structure and the same outline and detail
  parameters (`create_character` has no seed).
- **Report**: also the calls (`pixellab.py count`) and each asset's verdicts.
