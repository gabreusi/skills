# Playbook: a small sprite by hand (manual pipeline, up to 32 px)

The small class of the pipeline: a character, creature or object sprite on a canvas of at
most 32 px: one session, no gate and no judge unless the owner asks. Same setup as `icon-by-hand.md` steps 1-2
(`kind="sprite"` or `"character"`). Expected cost: about 0.2-0.3M price-weighted tokens.

1. **Mode and folder** as in `icon-by-hand.md`.
2. **Concept**: 3 one-line variants that differ in pose or silhouette; pick one. At 32 px or less at
   most 3 mandatory elements (for a figure: the head, the pose, one prop).
3. **Proportions in numbers** before drawing: head units (2.5-3 chibi, 4-5 stylised), the pixel rows of
   head, torso and legs, the facing. Write them in `art-direction.md`.
4. **Rules**: the ```` ```selfcheck ```` block. Typical: `max_colors`, `stray` (outline colour; `lines:` for hair strands drawn as 1-px strokes),
   `l_corners`, `thin_band`, `margin`, `brightest` (eyes or a light), `lighter` (face lighter than
   hair or hood, a near limb lighter than the body behind it), `symmetry` only for a front view, with
   the light-side `same` group.
5. **One library query** for the main figure (`--kind character --size <WxH> [--motion ..]`).
6. **Silhouette first, as ASCII**: draw the sprite in one dark letter on `.` in `layers/sprite.txt`,
   render, and read it back with `selfcheck.py --ascii`. Measure with code what matters (head height,
   leg length, contact pixels with the ground). A pose at this size reads through the silhouette and
   the value of the limbs: separate an overlapping limb by value, never by an inner black line.
   Look at the silhouette alone: would you name the figure and its pose? If not, redraw it now.
7. **Fill the letters** with the value roles (2-3 per material, one light direction), then hue.
   Render `PY make.py`, then `selfcheck.py ... --ascii > selfcheck-1.txt` and `check.py ... > check-1.txt`;
   fix by coordinate in the ASCII source or explain.
8. **Animation or directions** (if the brief asks): `animation-by-hand.md` from its step 3: one ASCII block
   per frame (`animated=True`), keys first; look at `-contact-4x.png` and `-onion-4x.png`; run
   `selfcheck.py` on each frame's `-fN-1x.png`.
9. **Snapshot and ship**: `rounds.py snapshot W 1 --name <n>`; `rounds.py ship W`.
10. **On request only**: a blind read, a critique or a revision round (SKILL.md section 4). After the
   owner has seen the piece, fixes are patches.
11. **Report** as in `icon-by-hand.md`, ending with the `report:` line.
