# Workflow details (manual pipeline)

The manual pipeline is the skill's pipeline: every pixel is decided by the skill and drawn by code.
PixelLab is an option outside it (SKILL.md section 9). Why each stage exists, with the records behind
it: `../../../DESIGN.md` sections 11, 16 and 17.

## Work folder and export folder
`work.py new "<name>"` makes the work folder under `output.work_dir` (default `./pixel-art-work/`, which
keeps itself out of git with its own `.gitignore`) as `<date>-<slug>/`, or uses the folder the user named
(`--dir`). `rounds.py ship` ends by running `export.py`: the finished piece alone, as `<slug>.<ext>` in
`output.export_dir` (default `./pixel-art/`), in `output.formats` at `output.scales`. A name another
piece already took there is never overwritten (`<slug>-2`). Keys and values: `mode.py keys`; one piece in
another format or place: `export.py WORK --formats .. --scales .. --to .. --name ..`.
```
work.json             the slug (the exported file name) and the folder the session worked in
exports.json          what export.py wrote for this piece, and where
brief.md              the request as given
art-direction.md      concept, defaults, light and value plan, elements, roles, the ```selfcheck
                      rule block, explained check flags, open defects, decisions without library evidence
make.py               builds the piece; one function per element; applies patches/ before export
layers/*.txt          ASCII sources of hand-grid layers
patches/NN-slug.txt   persistent pixel fixes (scripts/patch.py); patches/rejected/ holds rejected ones
refs/                 references, trace outputs, sources.md lines (never in a git repo)
out/                  piece.export() output; out-values/ for the value render
state.md              the handover between stages (medium and scene pieces)
rounds/rN/            immutable snapshot of round N; rounds/best.json = best round and history
judge/                neutral-name sets for the judge (gate-rN/, pair-rN/) and its answers
check-N.txt, selfcheck-N.txt   detector and rule-list reports per round
refine-rN.md          the critic's findings for round N (refine loop)
final/                rounds.py ship: the shipped round's renders, ROUND.txt names it (export.py reads it)
```

## Size classes and sessions
The session the user talks to draws the piece, whole, and revises it by looking (SKILL.md section 3).
No gate, no lock, no judge unless the user asks (section 4). A `pixel-art-maker` is optional help for a
whole piece; a piece is never cut into stages across makers.

| class | how | colour and value |
|---|---|---|
| sprite, up to 32 px | the whole piece as hand ASCII, one pass | few colours, dither off, a rule block held by `selfcheck.py` |
| medium, 33-64 px | one pass from its construction or sheet, revised by looking | your call |
| scene or illustration | the whole picture in one script, in colour from the first render; composition may change at any time | free: no colour cap, dither where it serves |

## Notes on the steps
- **Concept.** 3-4 one-liners that differ in what happens or what is seen (not only colour); pick one.
  At 32 px or less, at most 3 mandatory elements. Legibility beats poetry.
- **Look up.** `construction.py find` for each main subject and the craft-rules command its sheet
  prints; `lib.py show <ids>` for other rules you want (the budgeted `lib.py query` loads one or two).
- **Rule list (sprites, and sets that must match).** The ```` ```selfcheck ```` block in
  `art-direction.md` (keys in `scripts/selfcheck.py` help): palette size, symmetry and which colours
  may break it (the light side), the outline colour and its corners, strays (with `lines:` for the
  colours drawn as 1-px strokes), value relations (`lighter: [[glass, brass]]`), the brightest
  colour's owner, slot plates for an icon, margins. A scene needs none of this.
- **Draw the whole piece.** A sprite: hand ASCII, the silhouette first if that helps you. A scene:
  everything, back to front, in colour, in one script; a rough full pass or a vector sketch first if it
  helps, then redraw per pixel. `STAGE=thumb` (a 1-bit silhouette and a notan in `out-thumb/`) is a
  view you may look at, not a stage to pass.
- **Colour.** Sprites: ramps as L, steps 0.08-0.15 apart, figure-ground dL >= 0.09, the brightest on
  the light source; `roles.set_hue(ramp, hue, chroma, hue_shift)`, shadows cool, lights warm. Scenes:
  what the picture needs; saturated where the light falls, paler with distance, dither for gradients.
  Hardware palettes: `roles.snap(hexes)` and read the L drift.
- **Look and revise.** After each render: 1x, 4x, a crop of each main element, the 32x tiles of a new
  detail (`view.py --tiles 16`); exact pixels with `view.py --ascii --crop`. Fix in `make.py` and
  render again while it gets better.
- **Detectors.** `check.py` prints `DETECTOR LEVEL x,y,w,h message`; `selfcheck.py` prints `RULE LEVEL
  x,y,w,h message`. Advice: a detector can be wrong (the `double` flags at part junctions of a 16-px
  icon were all false; on a scene, `stray` fires on flowers and specks that belong there).

## After the user has seen it: patches, not redraws
- `patch.py dump out/<n>-1x.png --box x,y,w,h --margin 2 --out patches/NN-<slug>.txt --finding "..."
  --manifest out/manifest.json`, edit the letters between the bars of `e` rows, then
  `patch.py apply out/<n>-1x.png patches/NN-<slug>.txt --out judge/try.png` to see it refused or
  applied. `make.py` applies `patches/*.txt` in name order on every render; `patch.py status` shows
  stale ones (the region under them changed).
- `recolor` and `ramp-shift` with `--patch-out` for a hue or light fix over an area.
- A patch that changes more than a quarter of its box is a redraw: stop and decide whether the defect
  is structural.
- Structural (silhouette, pose, composition): redraw in `make.py` and snapshot the new version
  (`rounds.py snapshot WORK N --name <n> --note "<why>"`). Patches whose region changed go stale and
  are reported; drop or redo them.

## A revision round, when the user asks for one
1. `check.py`, `selfcheck.py`, and `consolidate.py merge out/<n>-1x.png --out judge/merged.png` (read
   its report of near-duplicate colours) on the best round's 1x.
2. `view.py out/<n>-1x.png --tiles 16 --out judge/tiles-rN` for the flagged boxes; send the judge task
   `refine` (1x, zoom, tiles, detector lines, display scale, at most 8 rule ids with one-line rules).
   Save its answer as `refine-rN.md`. `NOTHING TO FIX` ends the loop.
3. For each finding seen `yes`: a fixer (`pixel-art-fixer`) with the image, the finding and the patch
   file name; each works on the previous fixer's result. Re-render with `make.py`.
4. `rounds.py snapshot WORK N --name <n>`, `rounds.py pair WORK N` (both showings and
   `<letter>-crop.png`, the patched area at 32x), judge task `pair` per showing with the fixed intent
   text in `state.md`, `rounds.py decide WORK N --first X --second Y`. Rejected: `rounds.py restore
   WORK <best>` (its patches go to `patches/rejected/`). At most 2 rounds.
5. `rounds.py ship WORK`; the report lists kept and rejected findings (`rounds.py findings WORK`).

## Cost
Price-weighted tokens: input x1, cache write x1.25, cache read x0.1, output x5 (API price ratios).
Targets: small 0.15-0.3M, medium or scene about 0.5M including judge and fixer calls. The fixed context
of a restricted agent (`pixel-art-maker`, `-judge`, `-fixer`) is about 15k; a general-purpose agent's
about 73k, so judges and fixers always run on the restricted types.

## Animation specifics
Recipe: `playbooks/animation-by-hand.md`; a tile or tileset: `playbooks/tiles-by-hand.md`; a set that must
match: `playbooks/asset-set.md`.
- Keys first as silhouettes (contact sheet), then in-betweens. Figures: one mannequin pose per frame
  (joint angles), so proportions hold; then clean every frame by hand.
- Look at `-contact-4x.png`, `-onion-4x.png` (feet and pivot drift) and the GIF at real timing;
  `frames.py flicker` and `drift` on `out/<n>-f*-1x.png` measure what the eye misses.
- Walk cycles: contact, down, passing, up per step; the head bobs 1 px; arms counter-swing legs.
- Patches on animations name their frame (`patch.py dump --frame N`).
