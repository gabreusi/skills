# Playbook: a piece that starts from an exemplar (manual pipeline)

Use it when the owner has a piece they accept that is close to what is asked: the same prop to be
adjusted, or another prop in the same setting, view and size. `exemplar.py list` shows what there
is; the owner adds one with `exemplar.py add IMAGE NAME` (their own piece, corrected or made by
hand). One session, hand work on letters. Why: `../../../DESIGN.md` section 14.5.

An exemplar gives the manner: the colours and what each is for, how edges, shadows, textures and
outlines are placed. It does not give the form of a new object. You bring that, in writing (step 3).

1. **Mode and folder** as in `icon-by-hand.md` steps 1-2. Copy `templates/from_exemplar.py` to the
   work folder as `make.py`, set `NAME` and `EXEMPLAR`, run it once: it copies the exemplar's rows to
   `layers/<name>.txt` and renders them. The render must equal the exemplar's `piece-1x.png`.
2. **Read the exemplar** before changing a letter: `NOTES.md`, `grid.txt` with its colour lines, the
   picture at 10x. Write in `art-direction.md` what each colour is for. You use only these colours;
   if you think one is missing, look again at how the exemplar solves that spot.
3. **Shape facts, for every object you add or redraw.** Write three to five facts that separate it
   from the things it could be mistaken for, then the same facts as coordinates on your canvas. An
   axe, against a knife: the head sits across the haft; the haft passes through the head and a stub
   shows beyond it; the head widens from the back to the edge; the haft is three to four times the
   head. If you cannot say what would make it read as the wrong thing, you are not ready to draw it.
4. **Keep, then change by hand.** Decide which rows and columns stay exactly as they are (say so in
   `art-direction.md`). Change the rest on the letters, a region at a time, the way the exemplar
   does it: runs of uneven length placed one by one. No generated texture or shading: `make.py`
   places no pixel, and no loop, modulo, noise or geometry call writes letters for you. Read your
   render back as letters (`view.py --ascii --crop x,y,w,h`) and look at it at 4x and 10x after
   each region. Lines follow the piece's projection (isometric: 2 px across per 1 px down, or
   straight up).
5. **The object alone.** For each object you added or redrew:
   `exemplar.py alone out/<name>-1x.png --keep "#hex,#hex,..." [--box x,y,w,h] --out out/<object>-alone.png`
   (its colours, and a box if the setting shares them). Look at it with nothing around: which of
   your shape facts show in the silhouette? Inside its setting almost anything passes (a blade in a
   stump is "an axe"). If it reads as the look-alike, redraw before going on. When the user
   asks for a blind read, this is the image the judge gets; pass is the right name at confidence 4 or 5.
6. **Check, every time**: `check.py out/<name>-1x.png --manifest out/manifest.json > check-1.txt` and
   `selfcheck.py ... --rules art-direction.md > selfcheck-1.txt` (rule: `max_colors` = the
   exemplar's count). Flags that the exemplar itself raises are the owner's choices: leave them.
7. **Snapshot and ship**: `rounds.py snapshot W 1 --name <name> --base`, `rounds.py ship W`.
8. **Done means** these exist: `final/<name>-1x.png`, `layers/<name>.txt`, `art-direction.md` (the
   colours' jobs, the shape facts, what was kept and what was changed), `out/<object>-alone.png`,
   `check-1.txt`, `selfcheck-1.txt`, `state.md` filled in. Report as in `icon-by-hand.md`.
