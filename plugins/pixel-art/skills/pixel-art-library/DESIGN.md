# pixel-art-library: design

Status: built, 470 entries (8 of them always rules). How a user's own rules join it: the plugin's `DESIGN.md`, section 9.

## Why
The rules were first kept as analysis sheets (the output of the `pixel-art-analysis` skill), 5-7k
words each. A generation test read them whole (about 330k tokens), used one or two rules per sheet,
applied rules outside the scope they were measured in, and produced a weak image that passed 15 of
16 numeric targets. This library is the working interface between that evidence and any generator: an agent names its needs as
facets, and gets back a small, ranked, scoped bundle (target: whole generation session about 80k
tokens; one bundle under 12k text tokens plus at most 6 images).

## Layout
```
SKILL.md              router for generating agents (how to query, how much to load, scope check)
DESIGN.md             this file
entries/<topic>/*.md  one rule per file (rule, anti-pattern, recipe or synthesis)
methods/<id>.md       one guide per generation method; methods/selection.yaml = selection matrix
data/vocab.yaml       facet vocabulary, aliases, neighbour values for gap lines, caveat metric keys
data/checklists.yaml  decisions each asset kind requires (head of every load plan)
data/config.yaml      where the analysis folder is (maintenance only; see Pointers)
examples/<id>.txt     ASCII examples: a small crop as value letters, one file per entry that has one
index.json, INDEX.md  built by `lib.py build`; INDEX.md is the facet guide (ids only, no rule text)
scripts/lib.py        query tool (uv inline script; finds the library from its own real path)
tests/                pytest suite
assets/               built by `lib.py assets` on a machine that has the analysis folder; git-ignored
```

## Taxonomy
Two kinds of facets.

**Gates** decide whether an entry may be used at all. An entry declares each gate as a list, or `any`.
A query value that is not in a declared list excludes the entry; an undeclared gate is open.

| gate | values (data/vocab.yaml) | derived from |
|---|---|---|
| kind | character, creature, item, icon, tile, prop, vehicle, scene, effect, ui | index `purpose`, `input_kind`, tags |
| view | front, side, three-quarter, top-down, isometric, oblique, perspective | index `projection` |
| material | skin, hair, fur, cloth, leather, metal, wood, bark, stone, ground, sand, glass, gem, liquid, water, ice, snow, foliage, grass, flower, fruit, bone, slime, clay, plastic, building, fire, smoke, fog, emissive, sky, cloud | tags and section 11 (not an index field) |
| motion | still, idle, walk, run, jump, attack, hit, loop, impact, secondary, sub-pixel, scroll | index `purpose`, `animation`, techniques, tags |
| style | modern, 16-bit, 8-bit, gameboy, 1-bit, low-color, painterly, lo-fi, anime, cute, chibi (`modern` is the implicit default: no gap line; cute and chibi are separate canons from anime) | tags, `style_axes.hardware_fidelity` |
| colors | `[min, max]` palette size | index `palette_size` |
| size | `[min, max]` subject long side in px (canvas long side for scene rules) | `main_subject_size`, `native_size` |

Entries with a motion are hidden from still-image queries. Colors and size fit as `in`, `stretch`
(within 1.5x of the range: used, flagged, ranked lower) or `out` (excluded).

**Ranking tags** do not exclude: `topic` (palette, ramp, shading, light, outline, line, aa, cluster, dither,
texture, silhouette, proportion, form, composition, framing, depth, detail-density, readability,
perspective, timing, spacing, cycle, fx, tiling, process, presentation; scene concerns are topics),
`light` (key-top-left ... dusk, night: the lighting setup) and `method` (the catalog ids).

## Entry schema
```yaml
id: <topic>/<slug>            # equals the path under entries/
type: rule | anti-pattern | recipe | synthesis
always: true                  # optional: a universal rule, in every load plan (see Always rules)
title: one line
scope: {kind, view, material, motion?, style?, colors: [lo, hi], size: [lo, hi], not_for: [..]}
topic: [..]; light: [..]; method: [..]
check: automatic check idea        # anti-patterns only (feeds a future validator)
steps: [entry ids]                 # recipes only: an ordered build sequence, no rule text
numbers: [{v, basis, caveat?}]     # basis = measured | target | guard
evidence: [{look}]                 # 1-3 items: what the evidence shows, in words and measures
sources: [ids]                     # opaque sheet ids (ref-NNN), or briefs/<test> for a generation test
failure_modes: [..]
conflicts: [..]                    # when merged sheets disagree, with the scope that separates them
---
The rule as one imperative instruction.
```
A local rule (user or project scope) also names its own images and where each number was read
(`evidence: [{sheet, src, look, box?}]`, `numbers[].from`, `sources: [{id, sha256?}]`); see Pointers
for the plugin's own.

Conventions, enforced by `lib.py check` where a machine can:
- Scope comes from the sheet's own measurements: the range a sheet states for the rule, else its
  measured value widened to 1.5x each way; a scope grows only when another source supports it.
  `not_for` comes from the sheet's transfer tests and pitfalls.
- Numbers from `cool_share`, `warm_share`, `pixel_share_of_fg` or `grid.score` need a `caveat`
  (their cutoff or denominator makes a copied target unreachable). Counts (steps, run lengths,
  frames) are preferred.
- Every number has a `basis`: `measured` (read or counted in the source), `target` (a goal the
  source proposes) or `guard` (a pitfall threshold, not measured). `show` prints target and guard.
- Rendered size (what `show` prints from an installed plugin) about 350 tokens at 1 token per 2.3
  characters; `check` warns above 350 and fails above 420 for one source, warns above 400 and fails
  above 450 for two or more distinct sources, so merging evidence always fits.
- Every evidence item's `look:` says what is visible, with measures where they matter (rows,
  columns, sizes, colours), so the rule applies with no image open.
- Generation-test lessons are entries with `briefs/<test>` sources; when a sheet shows the right
  way, it is merged in as a second source.

## Always rules
Most entries are narrow on purpose: measured on a few pieces and gated by facets, so a rule is not
stretched to a subject it was never seen on. That gating has a cost the owner met three times: a
correction recorded for one subject ("cloud lobes as equal, evenly lit balls", 2026-12-10) was scoped
to clouds, and the same mistake came back as smoke and as a coral of copied spheres (2026-12-13). The
mistake was never about clouds. An entry with `always: true` records such a correction as its class of
mistake:
- It holds for any art: `kind`, `view` and `material` are `any`, it names no motion, style or element,
  and `colors` and `size` are written wide and not gated. `check` refuses anything narrower.
- It carries a `check`: how to see the mistake on any subject. `not_for` names the few cases it does not
  cover; subject-specific numbers stay in the scoped entries (a cumulus's flat base is about clouds).
- `query` lists the always rules first, under ALWAYS, for every whole-piece query (a query for a part of a
  figure loads only that part's rules); the budget never drops them and they answer no decision.
- Cost control: one always rule renders in at most 360 tokens and the plugin holds at most 12, so the
  set stays near a quarter of a default plan. A thirteenth means merging two or scoping one.
- **The user's explicit request wins.** When the user asks for the opposite of an always rule, the
  generator follows the request and names the rule in its report; `show` prints that line (`UNLESS`)
  under every always rule. Silence in the request is not a request for the opposite.
- A user or project scope may add its own (`always: true` in a local rule); the cap counts the plugin's.
When the owner corrects a piece, ask first whether the mistake depends on the subject. If it does not,
it is an always rule (or a new case of one, added to its evidence); only what is true of one subject
becomes a scoped entry.

## Pointers (maintenance)
An entry ships as text. What its evidence points at stays with the analysis folder, on the
machine that keeps it: `library-pointers.json` there holds, per entry, the sheet and crop of each
evidence item (`sheet`, `src`, `box`, `frame`), where each number was read (`from`), each source's
hash and sections, and, per method guide, its votes and fingerprint sheets. `lib.py` merges that
file into the entries when it finds the folder (`--analysis`, `$PIXEL_ART_ANALYSIS`, or
`analysis_root` in the git-ignored `data/config.local.yaml`); lists are matched by position, and a
record that no longer matches its entry is a `check` error. The records of the ASCII examples
(source, image, box, frames) are in `library-examples.json` beside it.
- With the folder: `check` also verifies sheets, crops and hashes; `stale`, `trace`, `sections`,
  `assets` and `example --check` work. `show` adds where each number was read and the crop path.
- Without it (every installed plugin): the same queries, plans and rule text; `SEE` lines carry the
  description only.
- `check --public` fails when a file in this folder holds a pointer (an entry written with its
  full evidence and not yet moved, a machine path in `data/config.yaml`). `build --plugin` writes
  the same `index.json` on both kinds of machine.
- Crops are copied to `assets/<sheet id>/...` by `lib.py assets`. For measure_art zoom crops
  (rulers 40 px left, 18 px top) the native box is found automatically by sampling cell centers and
  matching them against `derived/native.png`, part natives and frames; a 1x crop is cut to
  `assets/<sheet>/native/` and the box recorded in `assets/manifest.json`.

## One source of truth
Rule text exists only in an entry body. Facet guides (INDEX.md), recipes (`steps`), decision
checklists, method guides and the selection matrix hold ids only. `check` fails when an entry
sentence (8+ words) appears in a second entry, in a method guide, SKILL.md or DESIGN.md, and warns on
near-duplicate rules (5-word shingle overlap of 45% or more). Rules that several sheets support are
merged into one entry listing every source; disagreements go into `conflicts` with the separating scope.

## Query and load plan
0. Always rules pass every whole-piece query ungated and head the plan (see Always rules).
1. Gate every entry; collect exclusions with their reason (shown as a sample). In a scene query, a
   material-matched entry of another kind (a campfire effect, a barrel prop) passes as an element
   rule: its kind and size gates refer to the element, and the plan says so on its line.
   A fire or emissive material adds `light=emissive` to the query.
2. Score: +3 per matched view, material or motion, +2 kind, +1 style; +1 per in-range colors and
   size, -1 per stretched; +2 topic, +1 light, +1 method when asked; +0.5 per extra source (max 1.5);
   anti-patterns +0.5; recipes +2 when facet-specific; element rules -0.5.
3. Decisions: for the asset kind's checklist (data/checklists.yaml) take 3 entries per decision
   (2 per requested material; `take` overrides), entries whose main topic is the decision's first
   topic first, then by score. Unanswered decisions print GAP.
4. Fill with remaining facet-specific entries scoring 4 or more; loosely related general rules are
   never used as padding.
5. Trim to the budget (default 12000 text tokens, counting a 120-token header and the primary plus
   first hybrid method guide; fill entries are dropped first); list up to 6 images (first evidence image
   of the top entries, w*h/750 tokens each).
6. Coverage: for each requested gate value, count entries in scope and their distinct sheets: none
   gives `GAP`, fewer than 3 entries or 2 sheets gives `THIN`; both name the entries that would fit
   with a neighbour value (`near` in vocab: run for walk, oblique for isometric), to adapt with care.
   `lib.py gaps` prints the same for the whole vocabulary.

## Method catalog
One guide per way of making the art (`methods/`), each with best uses, failure signatures from the
sheets and tests, pipeline, the tool that implements it today, and fingerprint sheets.

| method | status | tool today |
|---|---|---|
| hand-grid | backed (23 high votes) | none dedicated; numpy/Pillow from an ASCII map |
| index-buffer | backed (both generation tests) | plain numpy |
| parametric-spec | backed (22) | pxl.py |
| vector-raster | backed (25) | pxr.py (redo prototype) |
| paint-downscale | backed (11) | none (resize + palette snap + cleanup) |
| 3d-prerender | backed, weak (1) | none |
| procedural | backed (22) | numpy; pxl.py `scene` |
| stroke-organic | proposal (required by the mangrove test) | none |
| stamp-cluster | backed (4 sheets) | none |
| simulation | backed for particles; cellular rules are a proposal | pxl.py `particles` |
| palette-animation | backed (10) | none (index remap) |
| subpixel-recolor | backed (5 sheets) | none |
| frame-by-frame | backed (40) | hand-grid per frame; pxl.py frame export |
| modular-cutout | backed (1) | none |
| tile-assembly | backed (4 sheets) | pxl.py `tiles` (blob47, corner16) |
| heightmap-light | proposal | pxl.py light.py inside parametric-spec |

`methods/selection.yaml` maps kind x size x style to a primary method and hybrids, then adds methods
by motion and material. It encodes the test rule that the main figure is hand-drawn on the grid while
the setting may be generated: every scene row carries hand-grid as a hybrid and cites
`process/hand-draw-the-main-figure`.

## Build and update flow
- **Extract** (per sheet, with the analysis folder): `lib.py sections <id> 6 7 9 11 Evidence`, open
  each cited crop, merge into existing entries or create new ones with their full evidence, record
  the sheet's sha256; one Opus agent per 7-8 sheets (scope judgments need the larger model). Pilot
  cost: about 41k agent tokens and 15 agent tool calls per sheet. Then move the pointers out of the
  new files (Pointers).
- **Validate**: `lib.py check --public` (must be zero errors), then `lib.py build --plugin`.
- **A sheet changes**: `lib.py stale` lists entries whose source sha256 differs. Re-read only the
  changed sections of that sheet, update the affected entries' numbers, scope and evidence, and
  record the new sha256. Nothing else is rebuilt.
- **Gaps**: `lib.py gaps` and the query COVERAGE lines collect missing evidence; Phase B writes
  synthesis entries from several sheets for scene-level gaps.
- Sheets not yet in index.jsonl (new analyses) are not citable until the index is rebuilt.

## How a generator calls it
Before writing a spec or drawing, run `query` with the piece's kind, view, canvas, palette size and
materials; load the bundle with `show`; translate entries into decisions (ramps, light vector,
outline, dither off by default). When the selection matrix names a method the spec tool cannot
express (index-buffer, stroke-organic, hand-grid figures), use plain numpy beside it. Anti-pattern
`check` fields are inputs for automatic checks. `query --json` gives the plan to a pipeline.

## Decisions (owner, 2026-12-03, after the Phase A review)
- Size cap: 350/420 for one source, 400/450 for two or more sources.
- Scope reach: stated range, else measured value widened 1.5x; queries accept 1.5x outside as `stretched`.
- Numbers carry a required `basis` (measured, target, guard).
- `modern` is the implicit style and is never reported as a gap.
- Vocabulary added: materials flower, building, clay (alias matte), plastic, fog; kind vehicle; topic line.
- Scene queries keep element rules and the fire/emissive light inference.
- Opaque sheet ids (2026-12-04): entries cite sheets as `ref-NNN`; the map to sheet folders
  (`ref-map.json`) is in the analysis folder and `lib.py` resolves ids through it.
- Pointers out of the plugin (2026-12-10): see Pointers.

## Decisions (owner, 2026-12-13)
- Always rules: corrections that do not depend on the subject are recorded once, for any art, and load
  in every plan; an explicit request of the user for the opposite sets one aside. First set: stamped
  repeats, shapes that read but are crooked, one eye for the piece, an opening's ellipse, joins at
  contacts, colour through the medium, one light, named things findable.
