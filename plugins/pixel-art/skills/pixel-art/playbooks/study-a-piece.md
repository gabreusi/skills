# Playbook: study a piece I like and add rules to my library

For one to three pixel-art images the user likes (made by hand, by this skill or by PixelLab): measure
them, propose a few scoped rules, write only the ones the user accepts into their own library. User
rules live in the user or project scope, never in the plugin, so a plugin update keeps them. `S`, `PY`
as in `icon-by-hand.md`; `L` as in `critique-a-piece.md`. Expected cost: about 60-100k tokens.

**What a study must not do.** Copy the piece: no ASCII grid, no list of pixel coordinates, no full
palette in an entry; at most 3 hex values, a box, and numbers. An entry that lets someone rebuild the
work is a copy of it. No artist names or titles either: `art:` stays generic.
The one exception is step 9b: a small ASCII example of a crop, user scope only.

1. **Inputs.** The images; the scope: what the user says, else `library.study_scope` from
   `PY S/mode.py show` (default `user`); and, if the user says it, what they like about the piece (then
   rules aim there). Two or three pieces are better evidence than one: propose only what holds on all.
2. **Record and bring to 1x.** For each piece, a slug from what it is (`warm-knight`, not the file name)
   and a 1x copy: `PY S/refs.py unscale` when upscaled. User scope: copy the 1x file to
   `<user scope>/library/pieces/<slug>.png` (private data folder). Project scope: copy nothing (the
   `.pixel-art/` folder is committed; images stay out of git); the `look:` text stands in for the image.
   `sha256sum` the 1x file for `sources`.
3. **Measure.** `PY S/study.py measure <1x files...> --json <cache>/study/<slug>/measure.json`: grid,
   subject size, colours raw and after the JND merge, ramps (steps, L range and step, hue shift),
   outline (contour colours, contour minus interior L), clusters (single pixels), value spread. For an
   animation, also `uv run <skill>/../pixel-art-analysis/scripts/measure_art.py measure <file> --out <dir>`
   and `track`. Look at the piece at 1x and zoomed (`view.py --zoom 8`) and name the view, kind
   and materials yourself: code does not see them.
4. **What the library already says.** `L query --kind <k> --size <long side> --colors <after merge>
   [--view ..] [--material ..] --budget-tokens 2000`. A rule the piece already follows needs no new entry.
5. **Optional: mine the user's runs.** If the user has work folders with judged rounds,
   `L mine <folders>` lists rules whose fixes the pair judge rejected again and again and proposes
   disabling or narrowing them. Show the proposals with the candidates; nothing is written by `mine`.
6. **Propose 3 to 5 candidates, fewer on one piece.** Copy `templates/study-candidate.md` to
   `<cache>/study/<slug>/cand-N.md` for each and fill it. Each rule names a measurable property and a
   range ("4-5 steps per material ramp, median L step 0.06-0.09"), never taste ("make it natural").
   Scope = what the pieces show: size and colours about 0.75x-1.33x of one piece, the hull of several;
   view, kind and materials as seen; `not_for` names what the pieces cannot show. `provenance.pieces`
   is the number of pieces the rule held on; with 1, every number carries the caveat "one piece".
   Short: one or two sentences of rule, one number line, a one-clause `look:` (`add` refuses above 420 tokens).
7. **Duplicates and conflicts.** For each candidate, `L related <cand-N.md>`. A `NEAR-DUPLICATE` line, or
   a related rule that says the opposite (read it with `L show <id>`), changes the proposal: if the piece
   shows the existing rule holds on a narrower case, propose a scope that does not overlap, or a
   project-scope override (`--override <id>`, which disables that rule in the scope); if it is the user's
   own earlier rule, propose raising `pieces` or widening its range (`--replace`, same id). Name the
   plugin rule a candidate contradicts, if any.
8. **Show the candidates** to the user, one block each: id, the rule, scope, numbers, pieces, related or
   contradicted rule, and the proposed command. Ask which to accept, edit or drop. Write nothing yet.
9. **Write the accepted ones only:** `L add <cand-N.md> --scope <scope> [--override <id>]`. It refuses
   schema errors and near-duplicates and leaves nothing behind when it refuses. Then `L check` (0 errors)
   and one `L query` with the piece's facets: the new `local/...` ids must be listed.
9b. **Optional, user scope only: one ASCII example per accepted rule** whose technique shows in a small
   crop. Pick the box by hand at 8x (`view.py --zoom 8`), at most 32 px a side; preview with
   `L example <id> --piece <slug> --box x,y,w,h`, write the caption from the letters you see (rows,
   columns, letters), then add `--caption "..." --write`. It cuts from `library/pieces/<slug>.png`;
   `example` refuses `--piece` outside the user scope, and a project-scope study writes no example.
10. **Report:** the rules written (ids, scope, file), those dropped and why, the command to undo each
   (`L remove <id> --scope <scope>`), and `L list` to see them all (`my-library.md`).

A later study of another piece that confirms a rule raises its `pieces` and may widen its range to the
hull of the pieces; one that contradicts it narrows the scope or disables it. Never raise `pieces` without
measuring the new piece.
