# Playbook: an object or prop in 1 or 8 directions (PixelLab)

An option: only when the user asked for PixelLab (SKILL.md sections 0 and 9). By hand: `icon-by-hand.md`,
`sprite-by-hand.md` or `prop-or-scene-by-hand.md`, by size.
`S`, `PY`, `W`, `T` as in `character-8dir-walk-pixellab.md`. Every call: `pixellab.py fill object ...`,
`pixellab.py budget W`, the MCP call with the filled arguments, `pixellab.py log`.

1. **Mode** (`mode.py resolve --tools yes --request pixellab`; it must answer `pixellab`) and **direction**: `art-direction.md` with a pixellab
   block: `subject` (what it is, 1-5 words), `material` with colours, `parts` that identify it,
   `condition`; `size`, `view`, `seed`. Library query for the decisions the call takes (view, outline,
   palette size) and for the critic's rules.
2. **Pick the tool**:
   - one view, cheapest to compare: `create_image_pixen` (1 generation, seeded, `no_background`);
   - one view as a stored object (can be animated later): `create_1_direction_object` (10-15
     generations; small sizes return a sheet of candidates: `T get_object` shows them, `T
     select_object_frames` keeps one);
   - 8 directions: `create_8_direction_object` (size 24-168; 10 up to 84 px, 15 to 112, 25 above) or
     from a sprite you already have, `--set reference_base64=..` (props only: humanoid references
     are unreliable); seeded: `create_object_pro_flash --set n_directions=8`.
   Plan with `pixellab.py plan`; ask above the cap.
3. **Import**: one image: `pixellab.py import W <file> --as <name>-1x.png`; an object ZIP
   (`/mcp/objects/<id>/download`, rotations at the ZIP root): `pixellab.py import-zip W <zip> --name <name>`.
   Opaque backgrounds are keyed out from the border; a halo warning means look at the edge at 32x.
4. **Refine**: consolidation as its own round (look at before and after: a merge can fuse dark shades
   that carry a form); the critic and pair-judged rounds only when the user asks (SKILL.md section 4);
   pixel-level fixes by `patch.py`; content defects (a wrong part, a broken shape) by `fill edit --tool
   inpaint_image_pro_flash`; 8 directions: `frames.py drift` across them before and after.
5. **Animate** (optional): `fill animation --tool animate_object --set object_id=.. --set action="flame flickering"`
   (motion only), then `frames.py flicker` on the clip and export as in the character playbook.
6. **Report**: calls with templates (`pixellab.py count`), verdicts, files, the resolver's line.
