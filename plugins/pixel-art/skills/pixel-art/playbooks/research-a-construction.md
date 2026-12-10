# Playbook: research how a subject is constructed, into a construction sheet

Use it when `scripts/construction.py find "<subject>"` answers NO SHEET, or when a sheet exists and
its NOT COVERED or OPEN DEFECTS lines name what the request needs. Run by the agent
`pixel-art-researcher` (web tools), or by the session the user talks to. A maker never runs it.
The result is one file in the format of `templates/construction-sheet.yaml`, stored where the next
request finds it. Worked sheet: `constructions/head-front.yaml`. Why: `../../../DESIGN.md` section 15.

What a sheet is for: a maker follows structure better than prose, and the proportions that decide
whether a drawing is accepted were, before sheets, arithmetic a maker did on a sentence. A sheet
gives form, landmarks and where light falls. It does not finish a surface and it is not advice:
every line must be checkable against a picture.

1. **Look before researching.** `construction.py find "<subject>"` and `construction.py list`. If a
   sheet covers the request, return its name and stop. Note a sheet this one should be drawn on:
   a garment on a body sheet, a walk on a side-view body (`base:` in the template; read it with
   `construction.py show <base>` and place your landmarks from its landmarks).
2. **Work folder outside any git repository**: the one the task names, else
   `${TMPDIR:-/tmp}/construction-research/<subject>/`. Write `scope.md` there: the subject, the range
   asked (views, sizes, styles), three things it is mistaken for, and the questions to answer, which
   are the template's fields (one unit? the steps in order? the landmarks? variants and what
   changes? light? mistakes?).
3. **Search** with three or four queries in different words, naming only the general kind of
   subject, never the user's project, files or wording (how to draw it step by step; its
   proportions or anatomy for artists; its construction from simple forms; for small sizes, a
   pixel-art tutorial of it). Pick pages by different authors on different sites: two pages by
   one author, or one copying another, count as one source. Prefer pages that state steps and
   numbers; mix kinds (a drawing tutorial, an anatomy or reference text, a pixel-art tutorial).
   Skip pages that are only video or pictures, need a login, or list tips with no construction.
   Pages on one site by different named authors are independent; pages whose authors you cannot
   tell apart count as one.
   The page budget is `research.max_pages` of the config (default 8) unless the task gives one;
   never read more without asking. A fetch that returns nothing usable (a title only, a login
   wall) does not count: take the next page on the list, up to three such replacements.
   A search result's summary is not a source: nothing it says enters the table unless the page
   itself was read and says it.
4. **Read each page once**, with the fetch tool and this question, and save the answer as
   `notes/s<N>.md` with the address on its first line. Run independent fetches together.
   > Restate in your own words how this page constructs <subject> (<view>). Short numbered lines
   > under these headings, no quoted sentences: UNIT (what everything is measured in); STEPS in the
   > order the page draws them; PROPORTIONS, each as a number with what it is measured from and
   > to; LANDMARKS (named points that parts are placed from); VARIANTS (other builds, ages or kinds
   > and what changes, with numbers); LIGHT AND SURFACE; MISTAKES it warns about; LOOK-ALIKES it
   > tells apart. Where the page gives no number or does not cover a heading, write "not stated";
   > do not fill in from general knowledge. Say so if most of the page is pictures you cannot read.

   A page that fails or holds no construction is dropped with one line saying why; do not fetch
   that address again. Keep no picture, no downloaded file and no sentence of the page.
5. **Table before sheet.** `notes/table.md`: one row per quantity or step, one column per source,
   each cell a number or "not stated". Nothing enters the table from memory: what you believe and
   no page states goes in a last column `mine` and can only become a choice. This order matters;
   a sheet written from memory with sources attached afterwards hides where sources disagree.
6. **Reconcile**, row by row:
   - two or more sources agree (within rounding): `basis: sourced`, with their ids;
   - they differ: one entry under `disagreements` with every reading and its sources, the reading
     taken and why (the one most sources state; else the one that fits the sheet's sizes and styles);
     if the readings are different kinds of the subject, make them variants;
   - one source states it, or none: `basis: choice`, with `why` (say "no source read states it" or
     "one source states it" first, then why this value). Never hide a choice as sourced.
   - sources that agree on a form and give no number (a trunk flares at the ground, planes meet
     at a ridge) back the step or the shape fact, not a value: put their ids under `sources` there
     and mark the sizes you had to pick as choices. For many subjects this is most of the sheet.
7. **Write the sheet** from the template, every field, in this order of thought:
   - one unit that the subject itself supplies (a head, a radius, a trunk width), and the frame;
   - the steps in the order the sources draw them, each one arithmetic on the unit or a move
     between named landmarks, each naming the guides or landmarks that draw it. Do not stop at
     the block-in: go down to the smallest form that reads (a tree's leaf clump with its edge
     and its light, a fold, a plank), and say how the final outline departs from each guide.
     A maker paints what the last step leaves; a sheet that ends on ellipses gets ellipses
     painted (the owner's verdict on the first tree: "only green balls"). What a sheet leaves
     out is a way to generate texture, never the form of the parts;
   - landmarks a maker places parts from, named so that a line can say where it starts and ends;
   - shape facts, each against the look-alike it rules out; variants as sets of values;
   - light in two or three lines, the whole form first and then its parts, and on the sketch:
     `fill: lit | mid | dark | cast` on the closed guides that are planes or shadows; the mistakes the sources warn about; what is not covered;
   - a guide that only some variants have takes `only: [<variant>]`;
   - aliases: every word a request might use for the subject;
   - `rules`: the rule library already holds how pixel artists finish many surfaces, and its
     budgeted query does not deliver them. `cd <skill>/../pixel-art-library && uv run
     scripts/lib.py list --origin plugin > <work folder>/rules.txt` writes every rule on one line
     (id, sizes, the rule in a sentence): search that file for the subject's materials and parts,
     read the candidates with `lib.py show <id> ...`, and list at most eight ids whose SCOPE and
     NOT FOR fit the subject and the sheet's sizes. The sheet's reader gets them as one command.
   The advice test, for every line: can it be checked against a picture? "Clothes follow the body"
   cannot. "A set-in sleeve's seam runs from the shoulder top to the armpit" can. Rewrite or drop.
8. **Check, then look.** Write `sources.yaml` first (step 9), then
   `construction.py check <file> --sources sources.yaml` until it reports 0 errors (it holds the
   template: every number a named value with a basis, every step drawn, no address and no name
   of a source). Read `construction.py landmarks <file> --unit-px 8 --origin 0,0` once: a part that
   cannot sit where its numbers put it (an armpit outside the arm) shows there, not in the checker.
   `construction.py sketch <file> --steps --out sketch.png`, and open the image: does the last
   panel look like the construction drawing of the subject; does each step add what it says; do
   the variants differ visibly; is anything upside down or off the page? Fix the sheet's numbers,
   never the picture. A sheet whose steps cannot be drawn as guides is not yet a construction.
9. **Store.** `sources.yaml` in the work folder is `sources: {s1: {url, site, author, title}, ...}`
   (two sheets from one run may share it); `construction.py add <file> --sources sources.yaml`.
   It stores where the config says (`research.store`: the user scope by default; `plugin` for the
   plugin's owner working from a checkout, so that every sheet ships); `--scope project` for a
   project's own subject. `add` files
   the addresses in the private index of the user scope and refuses a sheet that names a source.
10. **Report**, short: the subject name; pages read and dropped; how many values are sourced,
   chosen and derived; each disagreement and the reading taken; what is not covered; which fields
   rest on one source or none. No address and no source name in the report.

**Stop** when every field is filled from two independent sources or marked as a choice, or when the
page budget is spent (what is still open becomes a choice that says so). With fewer than two usable
sources, store nothing and report "could not research <subject>: <why>"; the piece is then drawn as
unresearched (SKILL.md section 3).

**After the owner looks at a piece drawn from a sheet** (for the session the user talks to):
- A rejected piece is a finding about the sheet or this procedure. If the owner has not said what
  is wrong, ask what bothers them before changing anything: a guessed cause, once encoded, makes
  the next piece worse. Then name the field that was wrong or missing, fix the sheet
  (`add --force`), and check it on a different subject. Do not rerun or hand-tune the piece.
- The owner's own edit of a piece: `exemplar.py add IMAGE NAME`, and one dated line under
  `owner_notes` in the sheet saying what the edit shows about the form.
- A maker's `construction.py defect` lines are read at the next research pass of that sheet.

A sheet becomes a `pixkit` module only when its subject recurs, its landmarks are stable and a
maker's arithmetic is where errors enter (the head did). That is a maintainer's decision.
