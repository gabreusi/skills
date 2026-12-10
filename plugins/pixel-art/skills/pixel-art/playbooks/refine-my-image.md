# Playbook: refine an image I already have (any source)

For a pixel-art image the user brings: a sprite from another tool, their own drawing, an earlier piece.
Fixes are local, through text (`patch.py`), and each round is kept only if a blind pair judgement
prefers it. `S`, `PY`, `W` as in `icon-by-hand.md`.

1. **Record it**: `PY S/refs.py add W <image> --subject "<what it is>" --origin "<where it came from>" [--licence ..]`.
   Expected: `W/refs/<slug>-x.png` and a line in `W/sources.md`.
2. **Back to one pixel per art pixel** if it was saved upscaled: `PY S/refs.py unscale W/refs/<slug>-x.png --out W/out/<n>-1x.png`.
   It prints the block size and offset, or refuses when blocks are mixed (smoothing, JPEG, a non-integer
   scale); then ask the user for the original file. Already 1x: copy it to `W/out/<n>-1x.png`.
3. **Colours**: more than about 60 colours, or near-identical pairs: `PY S/consolidate.py merge W/out/<n>-1x.png --out W/out/<n>-1x.png`
   (merges only below the eye's threshold, invents no colour). With a set palette, `consolidate.py map`.
4. **Intent**: ask the user only for what you cannot see: what it is for and the display scale. Write
   the one fixed intent text in `W/state.md`.
5. **Round 1**: `PY S/rounds.py snapshot W 1 --name <n>` (the image as given is the first best). Do step 3
   after this snapshot and judge it as round 2 (`rounds.py pair`, `decide`): a merge at the JND can fuse
   dark shades that carry a form (offline PixelLab run, 2026-12-05: raw won once, merge once, one tie).
6. **Refine loop** (SKILL.md section 4): `check.py` and, if the user states rules, `selfcheck.py`; judge
   task `refine`; one `pixel-art-fixer` per finding, each writing `patches/NN-<slug>.txt` and applying it
   with `patch.py apply` to the current image (no `make.py` here: the fixed image becomes
   `out/<n>-1x.png`); `rounds.py snapshot`, `pair`, judge both showings, `decide`, `restore` on rejection.
   At most 2 rounds. A finding about content (a face, a hand, an extra finger, anatomy) is not a patch:
   report it, and with the user's yes redraw that part by hand as a round of its own: look up the part
   (`construction.py find`), `patch.py dump` the part's box, redraw its letters, `patch.py apply`,
   `rounds.py snapshot .. --note "redraw: <part>"`, and show before and after; without a yes it stays an
   open defect. When the user asked for PixelLab (SKILL.md section 9), the same finding goes to its
   inpaint instead: `PY S/pixellab.py fill edit --tool inpaint_image_pro_flash --set change="<what the
   area must show>" ...` (a mask box around it), the call, `pixellab.py import` the result as a new round.
   A fixer may decline a finding the critic misread.
   An animation: fix the frame, `frames.py propagate` to the others, `frames.py flicker` must not grow.
7. **Ship** the best round (`rounds.py ship W`) and report the findings kept and rejected, with the
   before and after images `patch.py apply` wrote.
Never redraw the image from scratch while calling it a refinement: a new design is a new piece.
