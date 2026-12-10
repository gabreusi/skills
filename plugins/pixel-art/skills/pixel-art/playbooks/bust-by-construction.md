# Playbook: a front-view head or bust from constructions (manual pipeline)

For a portrait, bust or large front-view head (the ball about 20-32 px in radius; the template is
128x128). The head, neck, shoulders and the hair's structure and light come from code that follows
the steps of a drawing tutorial; you design the character on top. One session, no gate, no
refine loop unless the owner asks. Why: `../../../DESIGN.md` section 14.

1. **Mode and folder** as in `icon-by-hand.md` steps 1-2. Copy `templates/bust.py` to the work folder
   as `make.py`, with `templates/art-direction.md` and `templates/state.md`. Run it once unchanged:
   `PYTHONPATH=<skill>/scripts <skill>/.venv/bin/python make.py`. It renders the example bust.
2. **Look at the construction**: `out/guide-4x.png` (ball, cross, side cuts, guide lines, eye boxes)
   and the printed landmark rows. Do not compute proportions yourself. To change the face, change a
   named ratio in `head.construct("anime", ...)`: `cut` (face width), `chin` (drop to the chin),
   `eye_h`, `eye_w`, `eye_gap`, `jaw`. `"classic"` is the realistic head (eyes at half height).
3. **Concept**, one paragraph in `art-direction.md`: who she or he is, the hairstyle in words (length,
   parting, fringe, where the ends fall), the clothes, the palette's mood, the light's side.
4. **Palette**: edit the role block. Hair has four tones (shadow, base, sheen, sheen core), skin
   three, the iris four from dark under the lid to light at the bottom. Keep hair steps apart by at
   least 0.08 OKLab L. Values first if unsure: `out/bust-values-4x.png`.
5. **Hair**: `hair.long_hair` and `hair.bob_hair` are worked styles; use one, or read them in
   `scripts/pixkit/hair.py` and write your style the same way in `make.py`: a back mass from
   through-points (`curves.shape`), its ends as locks with `behind=True`, the cap with a parting,
   then locks in front (`hair.add_lock(points, width, peak, blunt)`) and a fringe
   (`hair.fringe_locks(hair, hd, "swept" | "straight" | "curtain" | your table)`). Place every point
   from the head's landmarks (`hd.cx`, `hd.cut`, `hd.crown`, `hd.eye_top`, `hd.chin`), not from canvas
   numbers. Sides stay within about 8 px of the cheek unless the style is big on purpose. Then
   `hair.shade(hd, light=...)`. Paint `hair.back` under the figure, `hair.ends` over the shoulders
   and `hair.front` over the face, as the template does. Do not paint highlights by hand: move the
   band (`band`, `sag`, `thick`) or stagger locks (`offsets`).
   - Locks differ in width, length and curve. Wide clumps: `blunt` 0.5-0.65. Wisps: width 4-5,
     `blunt` above 1. A straight-cut fringe: `blunt` about 0.3, tips on one row.
   - Never a row of equal tapers: it reads as triangles. Never jitter an edge: it reads as noise.
6. **Face**: `head.features(hd, mouth="lips")` gives eyes, brows, nose, mouth and blush as stamps,
   mirrored about the face axis; `head.stamp` paints them. Change the eyes by changing the iris
   roles; for another eye shape, copy `head.EYE_LARGE`, edit the letters, and pass it the same way
   (one grid, mirrored; catchlights on the light's side of both irises). No mouth with lifted ends.
7. **Clothes**, the part that fails most. A garment is drawn on a body: place every part from the
   body's landmarks (printed by `hd.describe()`, drawn on `out/guide-4x.png`): the collarbone notch
   `hd.pit`, the shoulder tops `hd.shoulder_l/r`, the armpits `hd.armpit_l/r`, the arms `hd.arm_l/r`
   (they hang straight down outside the armpits) and `hd.chest` between them.
   - **The garment's sheet first**: `construction.py find "<garment>" --web no` (a hooded top, a
     top with sleeves; folds in general: `clothing-on-body`). The sheets draw the garment on a
     standing body in drawing order; a bust shows the part above the chest line, and `hd.pit`,
     `hd.shoulder_l/r`, `hd.armpit_l/r` are the sheets' pit of the neck, shoulder tops and armpits.
   - **Shape facts**, in `art-direction.md`: the sheet's, or with no sheet three to five facts that
     make this garment itself and not a plain top; then as coordinates taken from the landmarks.
   - **The neck stays short.** Do not lower the shoulders or raise the chin for a garment. A hood or
     a collar sits on the shoulders and hides the foot of the neck: it makes the neck look shorter.
   - **The neckline is centred on `hd.pit`** and small: a crew neck is the neck's width plus 2-4 px a
     side and 3-5 px deep; a V reaches at most 14 px below the pit. A wide dark hole under the chin
     reads as a missing chest.
   - **A hood** behind the neck is a roll that sits on the trapezius: it shows as a band 4-6 px thick
     that leaves the neck's sides, rises at most 3-4 px above the shoulder line and comes down to
     meet in front at the pit. Behind the neck (above the shoulder line, between the head and the
     roll) it is the hood's inside, one dark tone; in front it is two edges and the drawstrings.
   - **Sleeves and seams follow the arms.** A set-in sleeve's seam is a short curve from the shoulder
     top down to the armpit. The sleeve covers the arm mask and stands a pixel or two outside it:
     cloth is wider than the limb it covers (the garment sheets; a sleeve drawn exactly as wide
     as the arm reads as paint on skin). No line runs from the neck to the edge
     of the picture: that is not a seam, and it reads as a strap or a broken arm. If you cannot
     point to the landmark a line starts from and the one it ends at, leave it out.
   - **Cloth has thickness and hangs**: an edge that lies over something casts a shadow
     (`curves.cast_down`); the side away from the light is a tone down (`far_side`); at most one fold
     per armpit, a dark curve 2-3 px wide that starts at the armpit and tapers downwards and inwards
     within 8-12 px. Three tones per cloth and a darker line tone.
     `lib.py show form/cloth-fold-strokes form/cloth-tension-wedges-at-attachment`.
   - Draw the left half from through-points (`curves.shape`, `ribbon`) and mirror it. The neck is
     painted under the clothes; `opening` is where they leave skin bare.
   - **The garment alone**: `exemplar.py alone out/bust-1x.png --keep "<the cloth's colours>" --out
     out/clothes-alone.png`. With no head above it, is it that garment on a body with two arms?
   **Background**: one or two quiet tones that set the figure off; nothing that competes with the face.
8. **Check, every time** (the piece is not finished without these two files):
   `PYTHONPATH=<skill>/scripts <python> <skill>/scripts/check.py out/bust-1x.png --manifest out/manifest.json > check-1.txt` and
   `... <skill>/scripts/selfcheck.py out/bust-1x.png --rules art-direction.md --manifest out/manifest.json > selfcheck-1.txt`
   (the rule block in `art-direction.md`: at least `max_colors` and `stray` with `lines: [hair]`).
   Look at `out/check-4x.png`, the construction over the finished piece: eyes inside their boxes, the
   chin on its line, the hair crown above the skull, the face not hidden. Fix flags at their place
   or explain them in `art-direction.md`. Remove code that does nothing.
9. **Snapshot and ship**: `rounds.py snapshot W 1 --name bust --base`, `rounds.py ship W`.
10. **Done means** these exist: `final/bust-1x.png`, `art-direction.md` (concept, palette, the
   hairstyle and clothes in words, flags explained), `state.md` filled in, `check-1.txt`,
   `selfcheck-1.txt`. Report as in `icon-by-hand.md`, ending with the `report:` line.
