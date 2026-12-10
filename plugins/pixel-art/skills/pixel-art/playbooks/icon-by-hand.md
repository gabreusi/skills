# Playbook: an inventory icon or item by hand (manual pipeline, up to 32 px)

The small class of the pipeline: one session, the whole icon as hand ASCII; no gate and no judge unless
the owner asks (SKILL.md section 4).
`S` = `<skill>/scripts`, `W` = the work folder, and `PY` = the interpreter: run `export
PYTHONPATH=<skill>/scripts` once, then `<skill>/.venv/bin/python` (or the `uv run` line of SKILL.md
section 2). Do not store "PYTHONPATH=... python" in one shell variable: zsh does not split it.
Expected cost: about 0.15-0.3M price-weighted tokens.

1. **Mode.** `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} PY S/mode.py resolve --tools <yes|no> [--request manual]`.
   Expect `mode: manual` and a `report:` line; keep the line for the end. Another answer means the user
   asked for PixelLab or saved it: follow it (SKILL.md section 0).
2. **Folder.** `PY S/work.py new "<name of the icon>"` makes `W` with the templates and prints it; save
   `brief.md` there. In `make.py` set `W, H` to the
   canvas (an icon: 16x16, 24x24 or 32x32), `kind="icon"`, background transparent.
3. **Concept, one sentence**, after 3 one-line variants that differ in the object's type or view. Name
   the 2-3 shape features that make this object class readable at 1x (a key: a ring bow, a shaft,
   a toothed bit), and keep them in the silhouette: a bounding box filled with detail reads as
   a box.
   Decide the display scale (an inventory slot at 4x: 4) and the slot colours it will sit on.
4. **Rules first.** In `art-direction.md`, 5-8 rules in words and the ```` ```selfcheck ```` block.
   Typical for an icon: `max_colors`, `stray` with the outline colour, `l_corners`, `margin: 1`,
   `plates` (the dark, mid and light slot colours), `brightest` (the light source or the hero material),
   `lighter` for each value relation the read depends on (glowing glass lighter than its frame, a lit
   top lighter than a side), `symmetry` with a `same` group for the lit and shaded halves when the
   object is symmetric.
5. **One library query** for the main material or effect:
   `cd <skill>/../pixel-art-library && uv run scripts/lib.py query --kind icon --size <WxH> --material <m> --budget-tokens 2000`.
   Keep the 2-4 rules that fit (SCOPE, NOT FOR); name them in `art-direction.md`.
6. **Roles.** 2-4 values per material by OKLab L (`roles.ramp(name, L=[...])`), one outline or dark
   role, the light-source role brightest. Render `PY make.py values` once and check the value plan
   (`out-values/`): the read depends on value, not hue.
7. **Blockout.** In `layers/icon.txt` draw the shape with 3-4 value letters (a notan: the outline or
   darkest, a mid, a light, the light source), render (`STAGE=thumb`: `-silhouette` and `-values` come
   with it) and look at both: is it the object, by its outline or by its light (a lamp, a potion, a gem
   read by their inside)? If you would not name it, redraw before going on.
8. **Fill the whole icon as hand ASCII** in `layers/icon.txt` (`grid.from_ascii(text, legend, roles,
   mirror="x")` for the left half of a symmetric object; then recolour the far half's lit role to its
   shade role with one line of numpy, so light comes from one side). Fill `make.py` and render
   `PY make.py`. Outputs: `out/<n>-1x.png`, `-4x`, `-8x-grid`, `-values-4x`, `manifest.json`.
9. **Read back.** `PY S/selfcheck.py out/<n>-1x.png --rules art-direction.md --manifest out/manifest.json --ascii > selfcheck-1.txt`
   and `PY S/check.py out/<n>-1x.png --manifest out/manifest.json > check-1.txt`. Read the ASCII and the
   flags, not the picture: fix each flag in `layers/icon.txt` (by coordinate) or explain it in
   `art-direction.md` (a detector can be wrong, e.g. `double` at a junction of two parts). Repeat until
   both are clean or explained; look at the 8x grid once at the end.
10. **Snapshot and ship.** `PY S/rounds.py snapshot W 1 --name <n>`, then `PY S/rounds.py ship W`.
   Expected: `final/<n>-1x.png`, and the exported files `ship` prints (`<slug>.png` and a zoomed copy in
   the export folder): those are what the user gets.
11. **Only if the owner asks for a judgement**: a blind read (`rounds.py gate`, judge task `gate`), a
    critique or a revision round (SKILL.md section 4) with the display scale from step 3; every later fix is a patch (`patch.py`), never a redraw of the ASCII
    source after the owner has seen the piece, unless the owner asks for a different design.
12. **Report**: the exported files with their paths, the rule list and what it caught, flags explained, colours used, open defects,
    the cost, and last the `report:` line from step 1.
