# Playbook: a prop, character, isometric piece or scene by code (manual pipeline, above 32 px)

The pipeline above 32 px. The session the user talks to draws the piece itself, whole,
and revises it by looking. No gate, no lock and no judge unless the user asks (SKILL.md section 4).
`S`, `PY`, `W` as in `icon-by-hand.md`. Why: `../../../DESIGN.md` section 16.

## A. Prop, character or isometric piece (33-64 px)
1. **Mode** (`mode.py resolve`), keep the `report:` line. **Folder**: `work.py new "<name>"`, then `brief.md`.
2. **Concept**: 3-4 one-liners that differ in what is seen; pick one. A paragraph for a character.
3. **Look up**: `exemplar.py list`; `construction.py find "<subject>"` for each main subject, read the
   sheet and run the command it gives for the craft rules. A bust has its own playbook
   (`INDEX.md`); an isometric prop and a walk are drawn from their sheets (a figure that moves or turns:
   `animation-by-hand.md`; a tile: `tiles-by-hand.md`; a set that must match: `asset-set.md`).
4. **Draw the whole piece** in `make.py`: place parts from the sheet's landmarks
   (`sheet.load(..).place(..)`), draw the subject's own forms over them (the guides are scaffolding),
   light the whole form first and then its parts. Faces, hands and key details as hand ASCII.
5. **Look and revise**: 1x, 4x and a crop of each part; the object cut out alone when it sits in a
   setting (`exemplar.py alone`): does it read as the thing? Fix in `make.py`, render again, while it
   gets better.
6. **Detectors, as advice**: `check.py`, and `selfcheck.py` if you wrote a rule block (a game sprite
   that must sit on known backgrounds or match a set should have one: `max_colors`, `stray`, `lighter`).
7. **Ship**: `rounds.py snapshot W 1 --name <n>`, `rounds.py ship W` (it also exports the finished piece
   and prints the files). **Report** as SKILL.md section 8.

## B. Scene or illustration (above 64 px, or several subjects)
1. **Mode and folder** as above. **Concept**, 3-4 paragraphs: the moment, where the eye lands first,
   the light, and the small things that make the place alive (far trees, birds, flowers, a path).
2. **Look up** every main subject (sheets and their craft rules) and `exemplar.py list`: an accepted piece
   of a part (a trunk, a rock) is opened before that part is drawn. A subject with no sheet: research it
   (`pixel-art-researcher`) when web tools are there, else mark it `unresearched`. A sheet gives one
   instance in its own view: take the view from the scene (`--variant`, `--set`), and give every instance
   of a subject its own values (`form/instances-own-proportions-one-kind`).
3. **Solve the picture first, complete and in colour.** One script draws everything back to front (sky,
   far planes, ground, subjects, foreground). A quick full pass at the target size, or a vector sketch
   that you then redraw pixel by pixel, both work; never ship a downscaled sketch. Do not build it as
   silhouette, then values, then colour, and do not lock the composition: anything may move later.
   Give each element its own function and its own seeded random stream, so a later change to one
   element cannot move a pixel of another.
4. **Colour is free.** No colour cap. Saturate what is lit (sunlit grass and leaves are bright), keep
   far planes paler, and use dither where it serves: a sky's gradient, haze over the horizon, a glow.
   Value separation between a subject and what is behind it is something you look at in the render.
5. **Look and revise**, element by element: the whole at 1x and 4x, then a crop of each main element
   (`view.py --crop`). For each: does it read, does it have volume, is it alive? Fix the weakest first.
   Three or four full renders is normal. Snapshot a version worth keeping (`rounds.py snapshot`).
   Last, walk the picture once for sense (`lib.py show process/scene-plausibility-pass`): one snow
   line, every shadow against the one light, props in the scene's view, parts that connect, nothing
   tangent, repeats that differ inside one kind.
6. **Detectors, as advice**: `check.py` once near the end; fix real stray pixels and jaggies on the
   main figures, leave specks, flowers and dither alone.
7. **Ship and report** as in A. Offer in one line a critique or a revision round, on request.

## C. After the user's verdict (any piece built by one script)
1. **Write the verdict down first**, in the user's words, in `state.md`. Do not paraphrase it into a cause.
2. **Find the cause before changing anything.** Look at the element at 5x or more and name the field or
   line that produced what the user saw (a sheet's default view, a ratio applied at the wrong size, one
   recipe repeated). When the cause is a sheet's field, note it with `construction.py defect`.
3. **Change only what was named.** Keep the shipped script as `make-rN.py`, edit the element's function,
   render, and diff against the shipped render: no pixel outside the named elements may differ. Report
   the count. Snapshot the result as the next round and show a before and after of each named element.
4. **Do not over-correct.** "Artificial" or "all the same" asks you to find what repeats (equal spacing,
   equal size, one shadow recipe, one shape at several scales) and to vary that inside the same
   construction. Replacing the construction, or mixing kinds for variety, swings past the target:
   a cloud of balls became a shapeless mass, a uniform range became a collection (`../../../DESIGN.md` 16.4).
   Changing one property of a form (a tilt) keeps the form's strength (its volume, its parts).
5. **A change the user calls risky is shown, not shipped.** Render it as an alternative beside the
   piece (`A | B`, same crops) and let the user choose; make it the default only after they do.
6. **Encode after the user accepts the fix**, not before: a guessed cause written into a sheet or a rule
   makes the next piece worse. Then add the verdict to the sheet's `owner_notes` and the value's `why`.

## Delegating
A `pixel-art-maker` (the session's model) may draw a whole piece when several are wanted at once or the
job is long. Give it the work folder, the brief and the sheets' subject names. One piece, one maker:
do not cut a piece into stages across makers.
