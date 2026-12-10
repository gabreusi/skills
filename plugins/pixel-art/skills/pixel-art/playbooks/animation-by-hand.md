# Playbook: a sprite that moves or turns, by hand (manual pipeline)

A walk, an idle, an attack, an effect, or one figure shown from several directions, drawn frame by frame by
the session. No gate and no judge unless the owner asks (SKILL.md section 4). `S`, `PY`, `W` as in
`icon-by-hand.md`. Rules and timing tables: `references/animation.md`; effects and particles:
`references/effects-particles.md`.

1. **Mode and folder** as in `icon-by-hand.md` steps 1-2. Write the motion in numbers in `art-direction.md`
   before drawing: the action, the frame count and the ms per frame (`references/animation.md` ANI-08),
   whether it loops, the pivot (the point of support: the same pixel in every frame) and the directions.
2. **Draw the still figure first**, whole, with its own playbook (`sprite-by-hand.md` up to 32 px,
   `prop-or-scene-by-hand.md` part A above), and look at it until it reads. A figure that does not read
   carries that defect into every frame.
3. **Look up the motion**: `construction.py find "<motion>"`. A side-view walk is the sheet `walk-cycle-side`,
   drawn on `human-body-side`: its key poses are variants (`construction.py landmarks walk-cycle-side
   --variant passing ...`) and a mood combines with a pose (`--variant passing,tired`). NO SHEET (a run, a
   walk seen from the front or the back, a creature's gait): research it when web tools are there
   (`research-a-construction.md`), else write the key poses from your own knowledge and mark the piece
   `unresearched: <motion>`.
4. **Keys first**: the contact and passing poses, or the extremes of the action, as whole frames.
   `Piece(W, H, roles, frames=N, durations=[..])`, one `piece.layer(.., animated=True)` for what moves,
   `L.paste(arr, x, y, frame=f)`; a small sprite is one ASCII block per frame. A part that keeps its shape
   is one grid moved with its joint (`grid.shift`), so its pixels cannot change between frames; a 1-px
   detail (an eye, a buckle) is in every frame. Render and look at `out/<n>-contact-4x.png`: do the keys
   alone tell the action?
5. **In-betweens**, then the secondary motion (what hangs lags a frame). Every frame is redrawn, never
   interpolated. A far limb is darker and a near limb lighter, in every frame. A loop: the last frame leads
   into the first, and frame 0 is not repeated at the end.
6. **Look at the motion**: `out/<n>.gif` at its real timing, `-contact-4x.png`, and `-onion-4x.png` for the
   feet and the pivot (a planted foot stays on its pixels; the ground row does not move). Fix in `make.py`
   or the ASCII and render again, while it gets better.
7. **Measure what the eye misses**: `PY S/frames.py flicker 'out/<n>-f*-1x.png'` lists, by box, the changes
   inside regions that are otherwise still: a box on a part meant to be still is a flicker to fix, a box on
   a moving edge is the motion. `PY S/frames.py drift 'out/<n>-f*-1x.png' --ref out/<n>-f0-1x.png` must
   show no new colour. A sprite with a rule block: `selfcheck.py` on each `out/<n>-fK-1x.png`.
8. **Directions.** Each direction is its own drawing, from the sheet of its own view (`human-body-side`,
   `human-body-front`; a rigid prop: one `sdf.Scene` rendered at each view, `references/methods.md`, then
   finished by hand). The opposite side is a mirror (`grid.flip_x`) only when nothing on the figure has a
   side: a weapon hand, a scar and the lit side do not swap. One palette for all of them: `frames.py drift
   'out/<n>-*-1x.png' --ref <the first direction>`. Say in the report which directions were drawn, which
   were mirrored and which had no sheet.
9. **Ship and export**: `rounds.py snapshot W 1 --name <n>`, `rounds.py ship W`: the export folder gets the
   sprite sheet with its JSON and a GIF (and an `.aseprite` file or numbered frames when `output.formats`
   or the request asks: `export.py W --formats aseprite,frames`). Several clips for a game or a video:
   `PY S/frames.py export --clip <clip>='out/<n>-f*-1x.png' --base <n> --scale <k> --ms <ms> --out W/export`
   (numbered frames, sheets with Aseprite JSON, GIFs, `timing.json`), then `PY S/export.py W --bundle
   W/export` copies that folder to the export folder as `<slug>/`.
10. **After the owner has seen it**: a fix on one frame is a patch that names its frame (`patch.py dump
    --frame N`); a fix in a region that does not move goes to the other frames with `frames.py propagate
    --before .. --after .. --frames ..`; the flicker count must not grow. **Report** as SKILL.md section 8,
    with the frame count and timing, ending with the `report:` line.

An effect with a defined form (an impact, a slash) or a particle burst (an explosion, rain, sparks) is a
YAML spec rendered by `pxl.py` (`examples/md-impact.yaml`, `examples/pico8-explosion.yaml`);
`adapters.from_pxl` places it in a piece.
