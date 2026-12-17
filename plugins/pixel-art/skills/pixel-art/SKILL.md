---
name: pixel-art
description: Makes pixel art of any kind and size (icons, items, props, characters, animations, tiles, isometric pieces, scenes) by drawing it with code. The agent writes its own art direction, splits the piece into elements, builds each with the method that suits it (hand-drawn ASCII, masks and polygons, organic strokes and stamps, a 3D raymarcher, traced references and a code mannequin, SVG rasterized by coverage vote, YAML specs), and checks its own work with detectors and zoomed inspection; a blind critic judges it when the user asks. PixelLab is an optional generator, used only when the user asks for it (pixel-art-setup connects it). It also critiques a piece, or studies one the user likes into rules of their own library. Use whenever a request involves pixel art, sprites, tilesets or retro assets.
---

# pixel-art

You make the art decisions, code renders them, and you look at every render before going on. Reasons:
`../../DESIGN.md` (sections 2, 15, 16, 17). Craft rules: `../pixel-art-library/scripts/lib.py query`,
never whole sheets. Paths are relative to this folder (`<skill>`).

**Every piece, in this order; skip none** (details in the sections named). First read this whole file,
to its last line, and the playbook for the piece's class: steps 5-7 are only described further down.
1. `scripts/mode.py resolve` (section 0); keep its `report:` line.
2. `scripts/work.py new` (section 2): the work folder, with `make.py`, `art-direction.md` and `state.md`; save `brief.md` there.
3. `scripts/exemplar.py list`; `scripts/construction.py find` for each main subject, then the `lib.py query` it prints (section 3).
4. Draw in that folder's `make.py`, with pixkit (`Piece`, layers, `grid.from_ascii`, ...), ending in `piece.export("out")`.
   Never a script of your own that writes PNGs: the checks, snapshot and ship read what `export` writes.
5. Look at the renders (1x, 4x, crops) and revise; then `scripts/check.py` (and `selfcheck.py` with a rule block) on `out/<n>-1x.png`.
6. `scripts/rounds.py snapshot`, then `scripts/rounds.py ship`: the only way a piece reaches the export folder.
7. Report as section 8 says, last line the `report:` line.

**Any agent** (Claude Code, Codex, Gemini CLI, Cursor, OpenCode...). Take `<skill>` as this folder's real
path (`realpath`), so `../` paths reach the plugin when the skill is installed as a link.
`${CLAUDE_PLUGIN_DATA}` is filled in by Claude Code only; elsewhere it expands to nothing and the scripts
find the user's data folder themselves (`mode.py where` shows it). The agents named here
(`pixel-art-judge`, `-maker`, `-fixer`, `-researcher`) are role files, `../../agents/<name>.md`: start
one with your host's subagent feature (Claude Code: the Agent tool, that agent type; elsewhere: a new
subagent given the file's text after its front matter as instructions, the real path of each skill
its front matter lists under `skills:` (to read that SKILL.md first) or of this skill, then the task). With no
subagents, do the role yourself and say so in the report; a judge's verdict is then not blind. The
skills named here (`pixel-art-setup`, `pixel-art-config`) run the host's way (Claude Code:
`/pixel-art:<name>`; Codex: `$<name>`).

## 0. Pipeline: by hand, unless PixelLab is asked for (first, every request)
The skill draws the piece itself, by code: sections 1-8 are that pipeline and it is the default. PixelLab is
an option (section 9), used only when the user says "with PixelLab" in the request or saved it as their mode
with `pixel-art-setup`. PixelLab tools being connected is not a reason to use it.
`PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} python <skill>/scripts/mode.py resolve --tools <yes|no> [--request manual|pixellab]`
`--tools yes` when the PixelLab MCP server's tools are in your tool list (Claude Code: `mcp__pixellab__*`); `--request` only when the user
said "by hand" or "with PixelLab". It answers `manual` unless PixelLab was asked for; `ask`: ask the user
once, by hand first. The final report ends with the `report:` line. Never switch pipeline silently, in either direction: do not start
PixelLab on a request that did not ask for it, and when PixelLab was asked for and fails, ask before going
on by hand (the report then says "PixelLab unavailable").
**No art made** ("critique this", "study this piece", "show my rules"): no mode; playbooks `critique-a-piece.md`, `study-a-piece.md`, `my-library.md` (all: `playbooks/INDEX.md`).

## 1. The request
A brief has up to seven lines, any may be missing: idea · use (sprite, tile, icon, illustration,
animation) · size · palette · view · motion · whether references may be fetched; for an icon also the
display scale (inventory at 4x: 4; else `defaults.display_scale`). **You decide everything else**
(concept, framing, palette, light, methods) and write it to `art-direction.md` with the defaults you
took. Do not ask the user for decisions you can make and test.

## 2. Setup
- Work folder: `scripts/work.py new "<two or three words that name the piece>" [--dir <the folder the user named>]`
  makes it where the config says (default `./pixel-art-work/<date>-<slug>/`), with `make.py`,
  `art-direction.md` and `state.md` from `templates/`, and prints its path; save the brief there as
  `brief.md`. The slug is the file name the finished piece gets. A piece made before: `work.py find <file or name>`.
- The user gets the finished piece, not the work folder: `rounds.py ship` copies it alone, under a clean
  name, to the export folder (default `./pixel-art/`: `<slug>.png` and a zoomed copy; an animation: its
  sheet and a GIF), in the formats of `output.formats`. Where both folders are: `mode.py where`. Another
  format or place for one piece ("as Aseprite", "save it in assets/ui"): `scripts/export.py WORK --formats
  aseprite --to <dir>`. A lasting change ("always put my art in ..."): `mode.py set --scope user <key>
  <value>` (keys: `mode.py keys`), or `pixel-art-config`.
- Run code with `PYTHONPATH=<skill>/scripts` and `<skill>/.venv/bin/python` if it exists, else
  `uv run --with numpy --with pillow --with pyyaml python`. Prefix script calls with
  `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA}` (config and local rules). No images in a git repository.

## 3. The manual pipeline: how a piece is drawn
**The session draws.** Whoever the user talks to makes the piece itself, whole, and revises it by looking at
its own renders. No gate, no lock, no judge and no refine loop unless the user asks (section 4). A
`pixel-art-maker` (it runs on the session's model) is optional help, to draw several pieces at once or to
keep a long job out of the conversation; it is never a required stage. Why: `../../DESIGN.md` 16.

| class | how it is drawn | colour and value |
|---|---|---|
| sprite, up to 32 px (icon, item, small character) | the whole piece as hand ASCII, in one pass | the sprite rules: few colours, dither off, values ordered so the figure separates (rule block, `selfcheck.py`) |
| medium, 33-64 px (prop, character, bust, isometric piece) | one pass from its construction or sheet, revised by looking | yours to decide; the sprite rules when it is a small game sprite |
| scene or illustration, above 64 px or several subjects | the whole picture in one script, every element in colour from the first render; the composition may change at any time | free: no colour cap, dither where it serves (a sky, haze, a glow); value separation is something you look at, not a rule to satisfy |

One kind of piece is built from code constructions, in one session, with its own playbook in place of
the steps below: a portrait, bust or large front-view head (`pixkit.head`, `pixkit.hair`:
`playbooks/bust-by-construction.md`). An isometric prop and a small figure that walks are drawn from
their sheets (`isometric-solids`; `walk-cycle-side` on `human-body-side`), like any other subject.
First of all run `scripts/exemplar.py list`: when the owner has an accepted piece close to the request, start
from it (`playbooks/from-an-exemplar.md`); an exemplar gives the manner, you write the new object's shape facts.
An exemplar of a part counts too (a trunk, a face, a rock): open its image and `NOTES.md` before you draw
that part, even when a sheet covers the subject.

**Construction sheets, before any drawing** (`../../DESIGN.md` 15). For each main subject of the piece (the
body, each garment, each object or landscape element), named by its general kind (human figure, T-shirt, tree):
`scripts/construction.py find "<subject>" [--web yes|no]`.
It prints the whole sheet (steps in drawing order, landmarks, shape facts, variants, mistakes) and the command
for the library rules that finish that subject: run it. Guides are scaffolding, never the painted shape. Draw from the sheet:
landmarks in pixels with `construction.py landmarks` or `sheet.load(..).place(..)`, the guides over your
render with `construction.py sketch --over`, a field you cannot apply with `construction.py defect`.
A sheet's numbers are one instance in the sheet's own view: in a scene take the view from the scene
(`--variant`, `--set value=number`), and give two instances of one subject their own values, never one
shape at two scales.
NO SHEET: with web tools, start the agent `pixel-art-researcher` (`playbooks/research-a-construction.md`),
then draw from its sheet; a maker, or a session with no web access, says so, writes the shape facts from
its own knowledge and marks the piece `unresearched: <subject>` in `state.md` and the report.

How a piece goes (playbooks: `playbooks/icon-by-hand.md`, `sprite-by-hand.md`, `prop-or-scene-by-hand.md`; a
sprite that moves or turns: `animation-by-hand.md`; a tile or tileset: `tiles-by-hand.md`; several assets that
must match: `asset-set.md`):
1. **Concept**: 3-4 one-line ideas that differ in what is seen; pick one and say why. One sentence for an
   item, a paragraph for a character, 3-4 for a scene (the moment, where the eye lands, the light).
2. **Look up** each main subject's construction sheet and its craft rules (above), and the exemplars.
3. **Draw the whole piece.** A sprite: hand ASCII (`grid.from_ascii`; mirror with code when it is
   symmetric). A scene: solve the picture first, complete and in colour, back to front, with the small
   things that make a place (far trees, birds, flowers, a sun) from the start. A quick full pass at the
   target size, or a vector sketch that you then redraw pixel by pixel, both work; a downscaled sketch
   is never the piece. Do not stage it as silhouette, then values, then colour.
4. **Look and revise**: render, look at 1x, at 4x and at a crop of each main element (`view.py`); fix
   what you see in `make.py` and render again, while it gets better. Anything may still move.
   `rounds.py snapshot WORK N --name <n>` keeps a version worth keeping. A scene ends with one walk for
   sense (`lib.py show process/scene-plausibility-pass`): does each element stand as it would in the place?
5. **Detectors, as advice**: `check.py out/<n>-1x.png --manifest out/manifest.json` and, when you wrote a
   rule block, `selfcheck.py ... --rules art-direction.md`. A sprite holds its rule block (written
   before drawing: colours, symmetry, outline, strays, value relations, slot plates, margin). On a
   scene read the flags, fix real stray pixels and jaggies, and leave the rest: specks, flowers and
   dither are detail there, not defects.
6. **Ship**: snapshot, then `rounds.py ship WORK` (the latest snapshot): it fills `final/` and exports the
   finished piece (section 2), printing the files. Say in one line that a critique, a blind read or a
   revision round is there if the user wants one.

A human or humanoid figure of about 33 px or more takes its body from a sheet, `pixkit.head` or a
reference: coordinates guessed one by one come out as rectangles, domes and triangles. Once the user has
seen a piece, a local fix is a persistent patch (`scripts/patch.py`, `patches/NN-<slug>.txt`), so what
they liked stays as it is; a redraw only when they ask for a different design. A piece built by one script
is fixed in the script, and only where the user pointed: every other pixel must come out the same (how to
check it, what to do with a change the user calls risky, and how not to over-correct: `playbooks/prop-or-scene-by-hand.md`
part C).

## 4. Judging and revision, on request (both pipelines; `../../DESIGN.md` 6 and 16)
Nothing in this section runs by itself. The user asks ("critique this", "can you tell what it is?",
"refine it", "run the judge"), and then:
- **Critique**: `pixel-art-judge`, task `critique` (a keep list and at most 3 located defects, or none):
  `playbooks/critique-a-piece.md`.
- **Blind read**: `rounds.py gate WORK N`, judge task `gate`, on the silhouette, the values image or the
  coloured render: it names the subject cold; a wrong name, or a weak one with a different second
  guess, fails. An object drawn by hand is read alone, cut out of its setting (`exemplar.py alone`).
- **Revision round**, at most 2 unless the user says more:
  1. Detectors: `check.py`, `selfcheck.py`, `consolidate.py merge` (near-duplicate colours).
  2. Critic: `pixel-art-judge`, task `refine`, with the 1x and zoomed image, 32x tiles of flagged areas
     (`view.py --tiles 16`), the detector lines, the load plan's ALWAYS rule ids and at most 8 other library rule ids. At most 3 findings, each
     with box (<= 16x16), rule, evidence, `seen at display scale: yes|no` and target; or `NOTHING TO
     FIX`, which ends it. Findings seen `no` are dropped; a whole-form finding is reported, not patched.
  3. Fixer: one `pixel-art-fixer` per finding, in order, editing only through `patch.py` into
     `patches/NN-<slug>.txt`. It may answer "no fix".
  4. Judgement: re-render, `rounds.py snapshot`, `rounds.py pair WORK N`, `pixel-art-judge` task `pair` on
     each showing with one fixed intent text, then `rounds.py decide`: kept only if it wins both
     showings, else `rounds.py restore` the best (its patches move to `patches/rejected/`).
The judge (Read and Write only) sees images under the neutral names `rounds.py gate` / `pair` write,
never `out/<name>-1x.png`, and never a 1x file alone. Details: `references/critic.md`.

## 5. How to see and draw (you cannot see what you write until it renders)
- Your own look at the renders is the working check; the user is the judge. Look at 1x, at 4x and at
  crops, every time, before going on.
- You cannot read single pixels below about 32 screen px per art pixel. Read pixels as letters
  (`view.py --ascii --crop x,y,w,h`, `selfcheck.py --ascii`, `patch.py dump`) or at 32x
  (`view.py --tiles 16`); measure proportions, contacts and runs with code, never by eye.
- Hand ASCII (`grid.from_ascii`) up to about 32-48 px and for faces, hands and key details; above
  that, shapes in code. Let code mirror and repeat; vary every repeat.
- Organic forms: the brush and gestures (`brush.Brush` tips round/flat/cluster/line, `gesture.flick/
  arc/walk/contour/scribble/strand`) and `fields` (warp, voronoi facets, pack, iso, erode), never
  ellipses or identical stamps; rocks are designed planes, not blobs. Routes per subject (from a blind
  evaluation: clouds and 128-px terrain by the new tools; rocks, trees, small terrain by the old):
  `references/methods.md` recipes. Man-made forms: `draw.polygon/rect/line/iso_box`.
- Overlapping limbs at 48 px or less: separate by value (a lighter limb over a mid body, a one-step
  darker shadow under it), never with an internal black line. Keep gripping hands in a contrasting tone.
- Volume: one light direction, never bands concentric with the outline; the whole form lit first, then
  its parts. Lit layers and one `piece.light` are routed for soft lumped forms (clouds) at any size;
  elsewhere they are an option, and on 16-32 px sprites light is a per-pixel decision: hand-draw it.
- Colour: a sprite of 32 px or less keeps few colours, dither off and the brightest colour on its light
  source. A scene or illustration takes the colours it needs, saturated where the subject is (sunlit
  grass and leaves are bright), with dither for gradients and haze when it helps.

## 6. Sessions and delegation
Draw in the session the user talks to. When you do hand a piece or a part to a `pixel-art-maker`, give it
the work folder, the brief and the sheets' subject names; it draws the whole thing, updates `state.md`
and returns. Do not split one piece into stages across makers, and do not resume a maker after a wait.

## 7. Methods (adapter API: `references/methods.md`; tracing: `references/trace.md`)
| method (library id) | in pixkit |
|---|---|
| hand-grid, frame-by-frame | `grid.from_ascii`, `grid.to_ascii`, per-frame layers (`animated=True`) |
| index-buffer | `draw.*` masks, `draw.ramp_bands` (ragged seams, no dither) |
| stroke-organic, stamp-cluster | `brush`, `gesture`, `organic.*` (stroke and branch run on the brush) |
| procedural | `noise.*` (warp, ridged), `fields.*` (flow, voronoi, facet_normals, pack, iso, erode) |
| heightmap-light, 3d-prerender | lit layers + `lighting.Light` (~48 px up), `shade.shade_mask`, `sdf.Scene`; `relight.py` |
| reference-trace | `scripts/trace.py`, `trace.*`, `mannequin.Mannequin` |
| vector-raster, paint-downscale | `adapters.from_svg`, a `Layer(scale=k)` reduced by `raster` (weighted vote) |
| parametric-spec | `adapters.from_pxl` on a `scripts/pxl.py` YAML spec (`examples/`) |
| construction | `head.construct`, `head.features`, `hair.long_hair/bob_hair`, `curves.shape/ribbon/cast_down` |
Everything writes colour roles into layers of one `Piece`; `piece.export(dir)` writes `-1x`, `-4x`,
`-8x-grid`, `-values`, `-silhouette`, per-layer views and `manifest.json` (animations: sheet, contact
sheet, onion skin, GIF). Tags: `figure`, `emissive`, `allow_isolated`, `smooth`, `pool`.
References: an image the user brings first (`refs.py add`; `refs.py unscale` for upscaled pixel art),
the code mannequin, a web photo or 3D render only if the brief allows fetching, licence checked, and
after asking the user (file, URL, size, licence). Never trace another artist's drawing or pixel art.

## 8. Budget and report
A piece is one session: batch a render and its views in one command, edit `make.py` in small edits, read
only what you need. Report, short: first the exported files with their full paths, as `ship` printed them
(the work folder in one line, as where the sources are), the sheets and rules used, subjects marked
`unresearched`, what you would still improve, and that a critique or a revision round is available on
request; with a judge run, its verdicts and the patches kept and rejected; last line, the resolver's
`report:` line (`Made by hand by the pixel-art skill.`).

## 9. PixelLab, an option (`../../DESIGN.md` 12 and 17)
Only when section 0 resolved `pixellab`. PixelLab draws, you direct and refine. Build every call with
`scripts/pixellab.py fill <family>` from the ```` ```pixellab ```` block of `art-direction.md` and pass its
`arguments` unchanged; `plan`/`budget` before calls (over the cap: ask), `log` after, `import` the result.
Faces, hands, anatomy: PixelLab inpaint/edit; pixel defects: `patch.py`; a still-region fix goes to every
frame (`frames.py propagate`; `flicker` must not grow). Playbooks: `character-8dir-walk-pixellab.md`,
`object-pixellab.md`, `tiles-pixellab.md`, and the last part of `asset-set.md`. Tools missing: say so, and
offer to go on by hand or `pixel-art-setup`. Never ask for, read or print a PixelLab token.

## Files
`playbooks/` (INDEX.md), `references/` (workflow, critic, methods, trace, checks, pixellab-prompts), `templates/` (make.py,
art-direction.md, state.md, study-candidate.md, construction-sheet.yaml, pixellab/*.yaml), `constructions/` (sheets; `construction.py list`),
`scripts/` (work, export, check, selfcheck, view, patch, rounds, consolidate, refs, trace, pxl, mode, study, exemplar, construction, doctor; `pixellab.py`; `frames.py`). Do not recreate existing games' assets.
