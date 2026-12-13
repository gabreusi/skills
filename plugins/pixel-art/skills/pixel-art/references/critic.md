# Judging: gate, refine, pair

**On request only.** Nothing here runs by itself: the user asks for a blind read, a critique or a
revision round (SKILL.md section 4). The gates on blockouts and first renders described below are how a
blind read is done when it is asked for, no longer a step every piece passes.

A separate agent judges the work (`pixel-art-judge`: Read and Write only, so it judges by eye and
cannot measure pixels with scripts). Why it is shaped this way: in the earlier runs every open critique
round fixed what it named and broke the whole form (the anvil horn became a cannon, the knight a
horse), nothing compared a round with the one before, and critics listed 9-17 defects a round, mostly
local (`../../../DESIGN.md` section 11).

All images go to the judge under neutral names (`rounds.py` writes them: `S.png`, `V.png`, letters
for pairs). Never send `out/<name>-1x.png` (the name tells the subject), and never a 1x file alone:
the judge reads small images badly, so every set carries a zoom of at least 512 px, and a refine pair
carries the patched area at 32x.

## 1. Gate: is it what it should be? (blockouts, reopens, and the first full render)
`python scripts/rounds.py gate WORK N` writes `judge/gate-rN/S.png` (black silhouette, 1x and zoomed)
and `V.png` (values). Send task "gate" with `S.png`, then `V.png`. It names the subject and the pose
cold, with a confidence and a second guess.
- **Pass**: the name matches the subject class and pose (a stooped man, not an ape or a horse; an
  anvil, not a cannon), confidence 3 or more, and the second guess is not a different class.
- **Fail**: redo the blockout before anything else. Props seen from above, and small objects whose
  identity is their light or their inside (a lantern at 16 px was named a kettlebell and a backpack
  from its silhouette), often do not read as a silhouette alone; for them the gate passes on `V.png`.
- **Read gate** after the first full render (every class): the same task on `C.png` alone, the coloured
  render, cold. The silhouette can pass while values and colour sink the form: a 16-px lantern whose
  silhouette was named "lantern" read as "a brown sack or pot" once coloured. A fail sends values and
  colour back (a new round), not the silhouette.
- Refine rounds are not gated: a patch box is at most 16x16 and `patch.py apply` warns when more than
  a quarter of it changes, so a refine round cannot move the silhouette. A reopen can, so it is gated.
A cold read of the black silhouette caught the knight's horse ("four long legs ... a horse or deer").

## 2. Refine: at most 3 local findings, or nothing
Task "refine" with the 1x and zoom of the best round (neutral name), 32x tiles of the flagged areas
(`view.py --tiles 16`), the `check.py` and `selfcheck.py` lines, the display scale, the load plan's
ALWAYS rule ids and at most 8 other library rule ids, each with its one-line rule. The answer:
- `NOTHING TO FIX: <reason>` when nothing would visibly improve. This is a valid and often right answer.
- Or at most 3 findings: `F<n>` / `box: x,y,w,h` (at most 16x16) / `rule: <id or none>` / `evidence:
  <detector line, or the crop and what it shows>` / `seen at display scale: yes|no, <clause>` /
  `target: <shape or value relation>`.
The orchestrator drops findings seen `no`. A whole-form problem (the horn reads as a barrel) is reported
in one line and never turned into a patch: it is either accepted as an open defect or becomes a declared
reopen (blockout again, gate, pair). Local hygiene a detector finds (strays, near-duplicates, doubled
outline pixels) may be a finding only when it is seen at the display scale.

## 3. Pair: better than the best so far, in both orders
`python scripts/rounds.py pair WORK N` writes `judge/pair-rN/first.png` and `second.png` (best round
and round N side by side, sides swapped), `<letter>.png` (each alone, 1x + zoom) and, when round N added
patches, `<letter>-crop.png` (their area at 32x). Send each showing as its own task "pair" with the
crops and the intent text, then `python scripts/rounds.py decide WORK N --first <letter|tie> --second <letter|tie>`.
- One fixed intent text per piece, written once in `state.md`: verdicts change with its wording.
- Round N becomes the best only if it wins **both** showings. A tie or a split keeps the best round.
- Rejected: `rounds.py restore WORK <best>`. The round's patches are already in `patches/rejected/`
  and its findings in the history (`rounds.py findings WORK`).
Pairwise judges are swayed by position, so each pair is shown twice with the sides swapped (MT-Bench,
https://arxiv.org/abs/2306.05685). Sequential self-revision often turns good outputs worse, which is
why the best of the chain is kept rather than the last (https://arxiv.org/abs/2310.01798,
https://arxiv.org/abs/2408.03314).

## Two versions of a piece
When the user wants one picked: pair them (r2 against r1, both orders).

## Stop rule
Stop at `NOTHING TO FIX`, after a round is rejected twice in a row, or after 2 refine rounds. Ship the
best round (`rounds.py ship`). List what stays open in `art-direction.md` under "Open defects".

## The open critique (not in the pipelines)
The judge's task "critique" is for an owner who asks for a critique of a piece (`playbooks/critique-a-piece.md`):
a keep list, then at most 3 defects in the refine form (box, rule id, evidence, seen at display scale,
target), or `NOTHING TO FIX`. It writes a report, never the library, and its fixes are never executed
as model revisions inside the manual pipeline.
