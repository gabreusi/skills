# pixel-art: design

How the plugin is built and why. `README.md` says how to use it; each skill's `SKILL.md` is the
recipe the model follows. Where this file and the code disagree, the code is right and this file is
out of date. Numbers quoted below come from the maintainers' test runs (December 2026); their work
folders are not part of the plugin.

## 1. Why it is built this way

- **Quality bar.** Characters the skill drew alone read as "hieroglyphs": wrong anatomy, no faces,
  flat palettes. A PixelLab sheet of the same subject (64 sprites, 32x32, 3/4 view) was judged far
  better. Measured: PixelLab uses 53-64 colours per 32 px sprite (median 58); the skill used 4-15.
  Quantising the PixelLab sprites to 12 colours lost the beard and face. Merging only colours closer
  than the eye can tell apart (OKLab 0.025) takes them to 28-43 (median 35) with no visible change.
  Local image generators were tested and rejected.
- **PixelLab was the first answer to that bar, and is now an option.** The first design (2026-12-04)
  read the test above as "the skill is better at directing and refining than at drawing": whenever
  PixelLab was connected it generated, and the skill wrote the brief, picked palette and sizes, kept a
  set consistent and refined an image that was already nearly finished. Since 2026-12-10 the skill
  draws by hand by default and PixelLab runs only when asked for (section 17).
- **Refinement must be local.** Critique loops fixed local defects and broke the whole (a horn tip
  redrawn worse, a knight that drifted to a horse). Models also report faults that are not there.
  Simple, direct work did better than long loops. Hence: a capped critic that may say "nothing to
  fix", fixes that cannot touch anything outside a box, and a blind pair judgement on every change.
- **Fixes go through text.** A local test found the model reads unfamiliar pixel patterns at chance
  level at 4-16 screen px per art pixel and exactly only at 32x, but reads them exactly as letters
  on a grid. Every fix is an edit of a text dump of the pixels (`scripts/patch.py`).
- **The library grows from use.** The plugin ships about 450 written rules, each with the scope it
  was measured in. A user who likes a piece can have it critiqued against them, or studied into new
  rules of their own (section 9). The library is written knowledge: it ships no image. Rules that
  teach a visible technique may carry an ASCII example (value letters of a small crop that shows the
  technique, with a caption).

## 2. Two pipelines and the routing rule

The manual pipeline is the default; the PixelLab pipeline is an option the user asks for (section 17).

| | Manual pipeline (default) | PixelLab pipeline (option) |
|---|---|---|
| Used when | the resolver returns `manual`, or `ask` answered "by hand" | the resolver returns `pixellab`: the request said "with PixelLab", or the saved mode is `pixellab` |
| Generates | the skill, by code (`pixkit`, hand ASCII, construction sheets...) | PixelLab, through its MCP tools in the main session |
| The skill does | art direction, the whole drawing, looking and revising, checks; judging on request (section 16) | brief, sizes, palette lock, call budget, consistency across a set; the refine loop on request |
| Fixes | `patch.py` with `--patch-out` / `patches/*.txt`, kept across re-renders | `patch.py` on the PNG (refine loop); content defects by PixelLab inpaint |
| Details | sections 11 and 16 | section 12 |

**Routing** (`skills/pixel-art/scripts/mode.py resolve`, called first in every request, by the
orchestrating session only; makers, fixers and judges never resolve):

| request says | config `mode` | PixelLab tools in session | result | reason printed |
|---|---|---|---|---|
| "by hand" | any | any | manual | user asked for manual in this request |
| "with PixelLab" | any | yes | pixellab | user asked for PixelLab |
| "with PixelLab" | any | no | ask | asked for PixelLab, no tools: fix setup or go on by hand |
| nothing | no config file | any | manual | no config: by hand is the default |
| nothing | manual | any | manual | config says manual (names the file) |
| nothing | pixellab | yes | pixellab | config says pixellab |
| nothing | pixellab | no | ask | config says pixellab, no tools: fix setup or go on by hand |
| nothing | ask | yes | ask | config says ask |
| nothing | ask | no | manual | config says ask, no PixelLab tools |

PixelLab tools being connected never selects PixelLab by itself: only the request or a saved mode does.

Why the tool check is an argument: a script cannot see the session's tools, and reading MCP
configuration (`~/.claude.json`, `.mcp.json`) would read the user's token. The caller passes
`--tools yes` when tools named `mcp__pixellab__*` are in its list.

**The report line.** Every final report ends with exactly one of:
- `Made by hand by the pixel-art skill.` (the default, or the request or config said manual)
- `Made by hand by the pixel-art skill: PixelLab unavailable.` (PixelLab was wanted; tools missing, a
  call failed, credits ran out, or the call cap was reached, and the user agreed to go on by hand)
- `Made with PixelLab, refined by the pixel-art skill.`

`resolve` prints the line (or, for `ask`, the line for each answer). A run never switches pipeline
silently, in either direction: PixelLab is not started on a request that did not ask for it, and if
PixelLab was asked for and fails mid-run, the orchestrator stops, says what failed and asks; only a yes
switches to manual, reported as "PixelLab unavailable". Why: the user must always know which
pipeline made a piece, because their quality differs and the library learns from both.

Critique, study and library management (section 9) make no art and need no mode.

## 3. Plugin layout

Criteria: every model-invoked skill's description is loaded in every session, so there is one entry
skill that routes by mode and by intent; actions such as setup are user-invoked
(`disable-model-invocation: true`); agents are narrow, with only the tools their job needs (a
restricted agent's fixed context is about 15k tokens against about 73k for a general-purpose one).
Plugin `commands/` are the older format, so there are none.

| Component | Kind | Invoked by | Notes |
|---|---|---|---|
| `skills/pixel-art` | skill | model | the one entry skill; section 0 resolves the mode (by hand unless PixelLab was asked for); sections 1-8 are the manual pipeline, section 9 the PixelLab option; routes to the playbooks (`playbooks/INDEX.md`), including critique, study and library management |
| `skills/pixel-art-setup` | skill | user (`pixel-art-setup [check]`) | optional: checks the machine (`doctor.py`: a test piece drawn and exported in every format), shows where files go, asks where finished pieces and work files go, extra formats and the default mode, and saves the answers in the user or project scope; for the PixelLab option, tells the user the `claude mcp add` command and checks access with the balance tool (section 18) |
| `skills/pixel-art-config` | skill | user (`pixel-art-config [show \| key [value] \| reset [key] \| export piece]`) | shows and changes any single key (`mode.py keys`, `get`, `set`, `unset`), for the user or the project; exports an older piece again in other formats (section 18) |
| `skills/pixel-art-library` | skill | user (`pixel-art-library`) | the pixel-art skill calls `lib.py` by path; its description costs no context |
| `skills/pixel-art-analysis` | skill | model | "analyze this reference": the heavy path, a 5-7k-word sheet per image |
| `skills/pixel-art-analysis-batch` | skill | user | a collection of references, one analyst agent per file |
| `agents/pixel-art-maker` | agent (Bash, Read, Write, Edit), the session's model | the session, optionally | draws one whole manual piece; never a required stage (section 16) |
| `agents/pixel-art-judge` | agent (Read, Write) | the session, when the user asks | task kinds gate, pair, refine, critique (section 16) |
| `agents/pixel-art-fixer` | agent (Bash, Read, Edit), `opus` | orchestrator | one finding, one patch, only through `patch.py`; may answer "no fix" |
| `agents/pixel-art-analyst` | agent | analysis skills | one reference per call |
| `agents/pixel-art-researcher` | agent (WebSearch, WebFetch, Bash, Read, Write, Edit), `opus` | orchestrator | one subject per call: researches how it is constructed and stores a construction sheet (section 15); the only agent with web tools |

Playbooks (`skills/pixel-art/playbooks/<name>.md`, each a short ordered recipe with its checks) are
listed in `skills/pixel-art/playbooks/INDEX.md`: the by-hand recipes first, then the ones that make no
art, then the PixelLab ones with their by-hand counterparts.
Why playbooks and not more skills: one entry point routes better, and a playbook costs nothing until
it is read.

## 4. Data locations and precedence

| Scope | Where | Written at run time | Holds |
|---|---|---|---|
| plugin | `${CLAUDE_PLUGIN_ROOT}` (the versioned install folder) | never (maintainers only: `lib.py build --plugin`, `lib.py assets`) | skills, scripts, the library, palettes |
| user | `PIXEL_ART_HOME`, else `CLAUDE_PLUGIN_DATA`, else derived `~/.claude/plugins/data/<plugin>-<marketplace>/`, else `${XDG_DATA_HOME:-~/.local/share}/pixel-art/` (or an existing Claude Code data folder, below) | yes | `config.yaml`, `library/`, `palettes/`, `constructions/`, `exemplars/`, `cache/` |
| project | nearest `.pixel-art/` from the working directory upward (`PIXEL_ART_PROJECT` overrides); created at `CLAUDE_PROJECT_DIR`, else the git root, else the working directory | yes | `config.yaml`, `library/`, `palettes/`, `constructions/` (no cache, no images: it is committed) |

Precedence: project over user over plugin, for config keys (deep merge), for library ids and for
construction sheets of one subject.

From the Claude Code plugin reference: `${CLAUDE_PLUGIN_DATA}` resolves to
`~/.claude/plugins/data/<id>/`, is created on first reference and kept across plugin updates (`<id>`
is the plugin identifier with every character other than a letter, digit, `_` or `-` replaced by
`-`). It is substituted in skill bodies but not present in the environment of Bash commands. Hence
`SKILL.md` prefixes script calls with `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA}`, and the scripts also
derive the same folder from their own install path (`scopes._plugin_data_from_install`) when the
prefix is missing. The XDG fallback is for runs outside an installed plugin: development, and every
agent other than Claude Code (skills linked by the repository's `install.py`), where the prefix expands
to nothing. There, with `XDG_DATA_HOME` unset and no `~/.local/share/pixel-art/` yet, an existing Claude
Code data folder of this plugin is used instead, so all agents on a machine share one user scope.

Implementation: `skills/pixel-art/scripts/scopes.py` (`user_dir`, `project_dir`, `project_root`,
`load_config`, `validate_config`, `cache_dir`); `lib.py` loads it by path. Tests: `tests/test_mode.py`.

Folder layout of a scope:
```
config.yaml
library/entries/<topic>/<slug>.md     local rules, id local/<topic>/<slug>
library/disabled.yaml                 [{id, reason, date}] switched off in this scope
library/pieces/<slug>.png             user scope only: 1x copies of studied pieces (private)
palettes/<set>.json                   locked palettes (consolidate.py lock)
constructions/<subject>.yaml          construction sheets researched in this scope (section 15)
constructions/private/<subject>.sources.yaml   user scope only: the sources' addresses; never committed, never in a sheet
constructions/defects/<subject>.txt, needed.tsv   user scope only: makers' notes on a sheet; subjects asked for with no sheet
cache/library/index.json, INDEX.md    user scope only: merged index (lib.py build)
cache/views/, cache/critique/, cache/study/   user scope only: views and work files of lib.py and the playbooks
```

## 5. Config schema (`config.yaml`, user and project scope)

```yaml
version: 1
mode: manual                   # manual | pixellab | ask   (default manual, section 17)
pixellab:
  max_calls_per_request: 20    # generation calls one request may make; 0 = never call; above it, ask
defaults:
  size: 32                     # subject long side in px, or "WxH"
  palette: null                # null | a palettes/*.json name | a path (e.g. a locked set palette)
  max_colors: null             # null = no cap (merge below the JND only); a cap is opt-in
  display_scale: 1             # integer scale the asset is shown at (UI at 4x: 4); the critic judges there
output:                        # section 18
  work_dir: pixel-art-work     # work folders are <work_dir>/<date>-<slug>/; a path, or `user`: <user data folder>/work
  export_dir: pixel-art        # the finished piece, flat, as <slug>.<ext>; a path, or null: no export (it stays in final/)
  formats: [png, gif]          # png | jpg | webp | gif | aseprite | frames (gif and frames: animations only)
  scales: [1, preview]         # integer scales of the exported images; preview: the smallest that reaches 512 px
  background: "#ffffff"        # behind transparent pixels in a format with no alpha (jpg)
library:
  study_scope: user            # user | project: where a study writes when the user names no scope
research:
  allowed: true                # may construction research run (web pages are read)? false: pieces without a sheet are marked unresearched
  max_pages: 8                 # pages one research run may read per subject
  store: user                  # user | project | plugin: where a new sheet is stored. plugin: the plugin's owner
                               # working from a checkout, so that every researched sheet ships
```
Read with `scopes.load_config` (defaults, then user, then project); `validate_config` rejects bad
values; `mode.py set --scope user|project KEY VALUE` writes one key and refuses unknown keys and
invalid values (a list also as `a,b,c`); `mode.py unset` removes one key from a scope; `mode.py keys`
prints every key with the value in force, the scope it comes from and its meaning (`scopes.KEYS`, the
one place the keys are described: a test holds it equal to `DEFAULTS`); `mode.py show` prints the merged
config and the files it came from; `mode.py where` the scope folders, the work root and the export
folder. Credentials never go here.

## 6. The refine loop (both pipelines)

Since 2026-12-09 this loop runs only when the user asks for it (section 16); its mechanics are unchanged.

Input: a finished image (PixelLab output after consolidation, or a manual render). Rounds are
snapshotted with `rounds.py snapshot` (round 1 = the raw image); at most 2 refine rounds.

1. **Detectors**: `check.py out/<name>-1x.png [--manifest out/manifest.json]` (manual pieces have a
   manifest; PixelLab images run on the PNG alone), the `consolidate.py merge` report (near-duplicates),
   and for a set `consolidate.py map` distances against the locked palette.
2. **Critic**: `pixel-art-judge`, task `refine`, given the 1x and a zoomed image, 32x tiles of flagged
   areas (`view.py --tiles`), the detector lines, and at most 8 library rule ids with their one-line
   rules (`lib.py query`). It returns at most 3 findings, each with `box` (at most 16x16), `rule`
   (library id or none), `evidence` (detector line or crop), `seen at display scale: yes|no` with a
   clause, and `target`; or `NOTHING TO FIX`, which ends the loop. Findings marked `no` are dropped.
   A whole-form problem is reported, not fixed here.
3. **Fixer**: one `pixel-art-fixer` per finding, in order, each on the previous result; it edits only
   through `patch.py` and writes `patches/NN-<slug>.txt` with the finding and its rule id in the
   header. It may answer "no fix".
4. **Judgement**: `rounds.py snapshot`, then `rounds.py pair` best vs the new round, judged by
   `pixel-art-judge` task `pair` (both orders, one fixed intent text per piece in `state.md`);
   `rounds.py decide` keeps the round only if it wins both showings, else `rounds.py restore`. A
   rejected round's patches move to `patches/rejected/`, and its findings stay in the round history
   (`rounds.py findings`; `lib.py mine` reads them, section 9).
5. Stop after 2 rounds or `NOTHING TO FIX`; ship the best round.

The display scale is the brief's (an icon shown at 4x in a UI: 4), else `defaults.display_scale` (1):
"would a viewer see this?" keeps the critic off invisible nits, and the viewer sees the asset at the
scale it is shown. Cost target: critic about 20k, fixer about 20k per finding, pair about 20k; a full
loop under about 0.2M price-weighted tokens.

## 7. Shared tools

**ASCII patch tool**, `skills/pixel-art/scripts/patch.py` (core `scripts/pixkit/patch.py`):
- `dump IMG --box x,y,w,h [--margin 2] --out FILE [--palette P] [--manifest M] [--finding T] [--frame N]`:
  header (`image-sha256`, `region-sha256` of box plus margin, box, margin, optional finding), legend
  (symbol, RGBA hex, pixel count, role name from the manifest; `+` lines for palette colours not
  present), grid (rows and the read-only columns outside `|...|`). More than 62 colours in the region:
  refuses and asks for consolidation.
- `apply IMG PATCH --out OUT`: refuses on a changed image, an unknown symbol, a changed grid shape, or
  a change outside the box; writes OUT, `OUT.box-32x.png` and `OUT.full-4x.png` (before | after),
  prints changed pixels, warns above a quarter of the box.
- `status IMG PATCH...`; `recolor` (`--from --to`, box or mask) and `ramp-shift` (`--steps`), both
  with `--patch-out` to keep the edit as a patch.
- Persistent patches: `Piece.apply_patches("patches")` (called by `templates/make.py` before export)
  applies `patches/*.txt` in name order; a patch whose region changed is reported `stale` and skipped.

**Palette consolidation**, `scripts/consolidate.py`: `merge` (threshold `detect.NEAR_DUP_JND` = 0.025;
the more frequent colour absorbs the other, so no colour is invented; `--max-colors` opt-in), `lock`
(a set palette JSON), `map` (nearest palette colour, L weighted x2, lists far moves).

**Mode and scopes**: `mode.py resolve|show|where|set`, `scopes.py` (section 4).

**Library**, `skills/pixel-art-library/scripts/lib.py`: `query`, `show`, `build`, `check` merge the
three scopes; `list`, `related`, `add`, `disable`, `enable`, `remove`, `export`, `mine` manage the
user's own rules (section 9). Overlay ids start with `local/` (no plugin id may). Schema: the plugin
entry schema plus `origin: user|project` (must match the folder) and `provenance: {kind:
study|critique|manual|import, piece, date, pieces?}`; sources may be `piece|study|critique|hand/<slug>`
with an optional sha256; a missing evidence image is a warning (the `look:` text stands in). Same id
in user and project: project wins. To change a plugin rule: disable it in `library/disabled.yaml` and
add a local one (`add --override`).

**Study measurements**, `skills/pixel-art/scripts/study.py measure IMG...`: grid (exact unscale),
subject box, colours before and after the JND merge, ramps by hue (steps, L range and step, hue shift),
outline (contour colours, contour minus interior L, share in the darkest fifth), clusters (single
pixels per 100 px), value spread and light direction; with several images, the range over all.

Tests: `skills/pixel-art/tests/` (pytest, synthetic fixtures only) and
`skills/pixel-art-library/tests/test_lib.py` (precedence, disabled entries, schema, writing, listing,
disabling and removing overlay rules, export, mining, and the update case: delete and recopy the
plugin folder, local rules still returned, plugin folder unchanged).

## 8. Removed, and why

- **Cloudflare Workers AI and AUTOMATIC1111 backends and the hybrid route**: replaced by PixelLab,
  which generates at the target size with a real grid, where the hybrid route generated a smooth
  mockup that had to be reduced and repainted.
- **`gen.py reduce`**: it downscaled a generated figure to 32 px by vote and destroyed it; PixelLab
  output needs no reduction, and shape from a photo is `trace.py prep/fit`.
- **`gen.py file`** became `scripts/refs.py add`: an image the user brings is copied to `refs/` with
  origin and licence in `sources.md` before any use; `refs.py unscale` brings upscaled pixel art back
  to 1x exactly (block size detected; refuses when blocks are not uniform).
- **The open critique loop in the manual pipeline** (top 3 defects, model revisions): every
  critique-driven revision in the test runs was worse than the round before (section 11.2).

## 9. Study, critique and the user's library

A user who likes a piece (made by hand, by this skill or by PixelLab) can ask for a critique or a
study. The heavy path, `pixel-art-analysis`, writes a 5-7k-word sheet per piece; a user study is the
light path: measure, propose a few rules, write the accepted ones.

- **Critique** (`playbooks/critique-a-piece.md`): measures (`study.py`), detectors, one library query,
  one `pixel-art-judge` call, task `critique`: a keep list, then at most 3 defects in the refine form
  (box, rule id, evidence, seen at display scale, target), or `NOTHING TO FIX`. The orchestrator checks
  every defect against an ASCII dump of its box and drops what the letters do not show. Output: a short
  report beside the image or in its work folder. It writes nothing to the library.
- **Study** (`playbooks/study-a-piece.md`): 1-3 liked pieces, a scope (default `library.study_scope`),
  optionally what the user likes. `study.py measure`, one query, then 3-5 candidates (fewer on one
  piece) from `templates/study-candidate.md`: a measurable property and a range, a scope measured from
  the pieces, `provenance.pieces` (how many pieces the rule held on; numbers carry "one piece" while it
  is 1). `lib.py related` finds entries on the same decision (a shared topic and an overlapping scope)
  with their text similarity; a near-duplicate (word-set Jaccard >= 0.5) is refused by `add` unless the
  candidate replaces it (`--replace` for the user's own rule, `--override` for any other, which
  disables it in the scope). The candidates are shown to the user; `lib.py add` writes only the
  accepted ones, re-runs the library check and rolls back on any error in the new entry.
- **No copies.** A study never writes a pixel layout, a coordinate list or a full palette into an
  entry; `look:` describes the technique and its numbers. An entry that lets someone rebuild the work
  is a derivative copy. The user scope may keep a 1x copy of the studied piece (`library/pieces/`,
  private); the project scope keeps no images, since it is committed. Like the plugin's rules, an
  accepted rule in the user scope may carry one ASCII example of a small crop of the piece
  (`lib.py example <id> --piece <slug>`, same 32 px and token limits, with a caption); it stays in the
  private user scope: `example` refuses `--piece` for any other scope and `check` flags a piece
  example found elsewhere, so the committed project scope holds no pixel layout of a studied piece
  (owner's decision, 2026-12-08).
- **Local rules come first in a query.** Up to 4 that fit the piece load before the plugin's own, so the token
  budget does not cut them; without local rules, queries are unchanged.
- **Managing rules** (`playbooks/my-library.md`): `lib.py list|show|disable|enable|remove`.
- **Mining the run records**: `lib.py mine <work folders>` counts, per library rule, the findings whose
  fixes the pair judge kept or rejected (the rule id is in each patch's `finding:` header) and proposes
  disabling or narrowing rules with at least 2 rejections and more rejections than keeps. It writes
  nothing; the user decides. Findings logged before the fixer recorded rule ids carry none.
- **Upstream**: `lib.py export --origin user|project --out DIR` writes the local entries as
  plugin-schema files for a maintainer to review: no `local/` prefix, `provenance` reduced to kind,
  date and pieces, piece paths, file names and hashes removed (`TODO` evidence and sources for the
  maintainer to fill). It never writes into the plugin folder and opens no pull request.

## 10. Decisions

1. **Fixer model: `opus`.** A fixer edits a grid of letters exactly and must recognise a wrong
   finding; a misplaced symbol costs a rejected round (a judge call and a rollback), which is more than
   the price difference on a 20k-token task. The judge stays `sonnet`: it compares and names.
2. **Findings are judged at the display scale, not always at 1x** (section 6).
3. **`.pixel-art/` is committed.** Its contents are project decisions a team shares (mode, call cap,
   local rules, disabled rules, locked palettes); none is a cache or an image. Work folders stay out of git.
4. **PixelLab call cap: 20 per request.** An 8-direction character with a walk cycle needs about one
   creation plus one animation call per direction (about 9), so 20 leaves room for one retry of each
   without letting a loop drain credits. The plan shows the count before the first call; above the
   cap the run asks.
5. **Export, small.** A rule the user's own work proved is the best evidence the library can get, but
   it reaches the plugin only through a maintainer's review.
6. **A study proposes, the user accepts.** One liked piece is weak evidence: few rules, scoped to what
   it shows, marked by piece count, so later studies can raise or narrow them.

## 11. The manual pipeline

Superseded in part on 2026-12-09 by section 16: the gates, the lock, the blockout stages, the fresh
maker per stage and the automatic refine loop described below are no longer the pipeline. This
section stays as the record of why they were tried. Still in force: snapshots, patches after the
user has seen a piece, hand ASCII up to about 32 px, the rule block for sprites.

Used when `mode.py resolve` returns `manual`, which is the default (section 17). Written in `skills/pixel-art/SKILL.md` section 3 and
`references/workflow.md`; recipes in `skills/pixel-art/playbooks/`.

### 11.1 What the earlier test runs showed
| run | stages it used | prevented a defect | did damage |
|---|---|---|---|
| bat, 32 px | one session: explicit rule list, left half by hand as ASCII and mirrored, a script reading the PNG back (symmetry, strays, L-corners, banding), 3 pixels fixed by coordinate | the read-back script found 3 pixels (a lone light pixel by the eye, two diagonal-only pairs) | nothing recorded |
| lantern, 16 px | concept, 3 thumbnails, thumbnail critique, values, detail, checks, critique round 1, fixes, no pair; 1.63M | the thumbnail critique named two value relations a script can test (glass darker than its surroundings, a handle lost on a dark slot) | round-1 critique: 11 minor items applied without a comparison; 8 `double` flags were false (part junctions); the cost |
| anvil, 48 px | concept, 3 "blockouts", thumbnail critique, detail, 2 critique rounds, model revisions; 5.3M | the thumbnail critique named the whole-form read cold ("a bird's head or a witch's hat") | the 3 blockouts were the same mass; a round-1 critique sent the maker back into the model, which rebuilt the horn into a "cannon"; the best round was overwritten |
| listener, first attempt | one long session from a brief, no critique loop | | (better composition than the rerun) |
| listener rerun | 3 thumbnails, gate-like read, 2 critique rounds; 4.8M | the thumbnail read caught "a hill with a person on top" | 17 defects in round 1, composition worse than the attempt without a loop |
| knight, 36 px | blockout from the mannequin, critique rounds; later pair judgements | a cold read of the black silhouette named the horse; the pair judge rejected a regression | a critique written as a pixel recipe turned the man into a horse |

### 11.2 Stages kept, changed and removed
| stage | decision | evidence |
|---|---|---|
| mode check and report line | kept, first | section 2 |
| concept: 3-4 one-liners, pick one | kept, text only, no judge call | cheap; it changed the maker's own pick |
| library query | one query per main element, 2000-token budget | the library stage cost 0.29-0.45M per test and few loaded rules were cited |
| explicit rule list + `selfcheck.py` | added, every size | the bat's read-back script; value majors are `lighter` / `plates` rules |
| blockouts | small: the hand ASCII is the blockout; props and characters above 32 px: one; scenes: two from different crops or sources | 3 variants of one mass bought nothing; crops that differed gave the pair something to choose |
| silhouette gate (blind, cold) | on every blockout and declared reopen | knight horse, anvil wedge, listener hill: whole-form reads, all caught cold |
| values then colour, checked by code | `check.py` (separation) and `selfcheck.py` (`lighter`, `plates`), no judge | value merges were the most frequent majors |
| detail element by element | kept | where the art is made |
| cleanup after the lock | every fix is a persistent patch (`patch.py`, `patches/*.txt`) | the anvil horn: a local defect sent the maker back into the model |
| full critique and model revisions | removed; replaced by the refine loop (section 6) | every critique-driven revision was worse |
| structural change after the lock | only as a declared blockout reopen: snapshot with a note, new gate, pair against the best | the anvil horn and the knight hunch were blockout-level changes made as "detail" |
| snapshot of every round | kept, before any change | the anvil's best round was recoverable only from transcripts |
| pair judge, both orders | on every refine round and reopen, with 32x crops of the patched area | rollback caught a real regression |
| fresh maker per stage | above 32 px; small pieces run in short sessions | 39% of spend was a long session re-reading itself, 12% cache rewrites after waits |
| ship the best round | `rounds.py ship` copies it to `final/` | the anvil |

### 11.3 Size classes (the long side of the canvas)
- **Small, up to 32 px** (icon, item, small sprite): the blockout as a hand-ASCII notan (3-4 value
  letters), gated cold on the silhouette and then on the values image, passing on either; the rest in
  a short session; a read gate on the first coloured render; no refine loop unless the user asks. Why
  32: the whole piece as ASCII is at most about 1,100 characters, which the model reads and edits exactly.
- **Medium, 33-64 px** (prop, isometric piece, character): a fresh maker for the blockout, the gate, a
  fresh maker for values, colour, detail and checks, the read gate, then the refine loop (at most 2
  rounds). Why: above about 32-48 px the piece is built from shapes in code, and the whole-form
  failures of the test runs (knight 36 px, anvil 48 px) happened in this range.
- **Scene, above 64 px or several subjects**: two independent blockouts, gate each, pair-pick, then as
  medium; detail may take one maker session per main element.

The gates on small pieces came from validation runs of a 16 px lantern icon: without a gate the remake
read as "a framed box or window"; with a silhouette gate alone, the silhouette passed but the coloured
icon read as "a brown sack or pot"; two 16 px silhouettes were named "kettlebell" and "backpack", so
the small blockout became a notan gated on S then V, and every class got a read gate on the first
coloured render (a fail redoes values and colour, not the silhouette).

### 11.4 Rounds
r1 the blockout (r1, r2 for a scene's two), then the first full render snapshotted with `--base` (best
by declaration: a render is not judged against a blockout), then one round per refine pass or reopen,
each judged in pairs against the best. A rejected round's patches move to `patches/rejected/` and its
findings are logged (`rounds.py findings`). Cost target per piece, price-weighted: small about
0.15-0.3M; medium about 0.5M.

### 11.5 Known limit
In the lantern validation (three remakes, each judged blind in pairs against an earlier piece, both
orders), the gates fixed identity (run 3 read as a lit lantern cold, twice) at under half the earlier
cost, but all three remakes lost every pair. Every loss was about value and colour: the earlier piece
lets the glow light the whole body; the remakes keep a dark frame around a small light. Proposed, not
built: after the notan lock, two colour variants that differ in key (glow-dominant vs frame-dominant)
rendered in one session and pair-picked blind, and a `selfcheck` rule for the light source's area
share. Until then the small manual class does not reach the quality floor set for it.

## 12. The PixelLab pipeline

An option since 2026-12-10 (section 17): it runs only when the resolver answers `pixellab`. What is
built and decided below is unchanged. Recipes: `playbooks/character-8dir-walk-pixellab.md`,
`object-pixellab.md`, `tiles-pixellab.md` and the last part of `asset-set.md`.

### 12.1 Facts checked at the source (2026-12-04)
| fact | source |
|---|---|
| MCP tool names, parameters, enums, defaults, prices in generations, ZIP layouts, download URLs (no auth: the id is the key), `wait_for_jobs`, `get_balance`, `get_upload_url` | PixelLab MCP tool guide, `https://api.pixellab.ai/mcp/docs` |
| REST v2 schemas (Outline, Shading, Detail, CameraView, Direction enums; inpaint, edit, enhancer, tileset, character-v3, animate-with-text-v3 requests; `drift_threshold`) | `https://api.pixellab.ai/v2/openapi.json` |
| endpoint list | `https://www.pixellab.ai/llms.txt` |
| ownership, commercial use, no training, official API only | PixelLab terms of service, 2026-10-30 (read by the maintainers; users should read the current terms) |
Prompting findings and their labels: `skills/pixel-art/references/pixellab-prompts.md`.

### 12.2 What is built
- **Templates** `skills/pixel-art/templates/pixellab/<family>.yaml`, families character, animation,
  object, tileset, image, edit, utility, plus `_shared.yaml` (choice patterns, noise, banned terms and
  patterns, word budget by size). Each: `version`, `status`, text `fields` with word budgets, per tool
  the text and structured parameters, and `rules`.
- **Filler** `scripts/plab/prompts.py`, CLI `scripts/pixellab.py fill|plain`. Refuses missing fields,
  out-of-enum or out-of-range values, sizes not a multiple of 4, texts over budget, a structured choice
  repeated in the text, quality noise, artist, work or style-source patterns and existing game titles,
  unfilled placeholders, template rule violations.
- **Calls** `scripts/plab/calls.py`, CLI `pixellab.py plan|budget|approve|cached|log|balance|count`. A
  *call* is one billed job (an animation over 8 directions is 8 calls); getters are free. `log` refuses
  a call without a template, scrubs credential-like keys and inline images, writes `WORK/calls.jsonl`
  and a line in `WORK/sources.md`. `budget` exits 3 over the cap; `approve` records the user's yes;
  `cached` finds an identical call already paid.
- **Import** `scripts/plab/ingest.py`, CLI `pixellab.py import|import-zip|stage`: an immutable raw copy
  in `WORK/raw/` and a working copy in `WORK/out/`; opaque backgrounds keyed from the border; `stage`
  makes a refine unit per direction so `rounds.py` and the judge work unchanged.
- **Consistency** `scripts/plab/motion.py`, CLI `scripts/frames.py flicker|drift|propagate`.
- **Export** `scripts/plab/video.py`, CLI `frames.py export|contact`: numbered PNGs, sheets with
  Aseprite JSON, GIF previews, contact sheets, `timing.json`.

### 12.3 Decisions
1. **No REST client.** The token stays in the user's MCP configuration; nothing in the plugin reads it.
   PixelLab's prompt enhancers (REST only) are therefore not used.
2. **Character route**: a seeded `create_image_pixen` south frame, then `create_character` v3 with
   that frame as reference, then `template_action: walking`. Seeds make prompt tests repeatable, and a
   content defect is fixed once on the first frame before it is rotated.
3. **Consolidation is a judged round**, not a silent step: in an offline run the JND merge lost once
   (fused dark leg shades), won once, tied once.
4. **The orchestrator is the fixer** when the `pixel-art-fixer` agent is not registered; it edits only
   through `patch.py` and may decline a finding.

### 12.4 Validation status
Offline (three 32 px sprites from a PixelLab sheet): colours 57/58/58 -> 41/40/43 at the JND; critic
gave nothing to fix once and 3 findings twice; 2 single-pixel patches applied (2 findings declined as
misreads), both won 2/2; refined beat raw 2/2 on all three. Not yet run with the PixelLab server
connected: the template test (8 calls, verdicts into `pixellab-prompts.md`), an 8-direction knight
with a walk cycle under the cap, and the enhancers.

## 13. pixkit: layers of colour roles, methods, tracing

**Representation.** A piece is a canvas `W x H`, a role table and an ordered stack of layers
(optionally per frame). A layer is an `H x W` array of role ids (0 = empty) with a name, a z value, the
method that made it, the path of its source, and tags (`figure`, `emissive`, `allow_isolated`,
`smooth`, `pool`). Alpha is binary. Layers compose back to front by overwrite; post-composite passes
(outline, selout, patches) run on the composed role buffer. A role is a named step of a ramp
(`skin.0` .. `skin.3`) with a target OKLab L and later a hue path and chroma; colours are computed in
OKLab and clipped to sRGB, so the value plan survives colouring. A fixed or hardware palette is applied
last by snapping each role to the nearest palette colour (L weighted twice).

Why roles and not RGBA layers: value-first renders are another mapping of the same buffers; palette
swaps change one table; detectors get semantics a PNG lacks (figure mask, emissive pixels, intended
isolated pixels); each element stays separable.

**Resolution.** A layer may be authored at `k` times the target (4-16) and reduced by the raster core
(`pixkit/raster.py`): binary alpha from coverage, then the dominant role by vote weighted by layer
priority; `mandatory` layers keep cells above `min_cov`; one sub-pixel offset for all frames of an
animation. Native layers (hand-grid) skip it.

**Methods.** The catalogue is the library (`pixel-art-library/methods/selection.yaml` and the guides
in `methods/`); adapters in `scripts/pixkit/` turn each method into a layer:

| Method (library id) | Adapter | Source |
|---|---|---|
| hand-grid, frame-by-frame | `grid.from_ascii` (legend char -> role; mirror; per-frame maps) | ASCII |
| index-buffer | `draw` (polygons, lines, masks, ramp bands with ragged seams) | code |
| vector-raster | SVG rendered by `rsvg-convert` at `k`x, reduced by the raster core | `.svg` |
| stroke-organic, stamp-cluster | `organic.stroke/branch/blob/lobes/tuft/scatter/perturb` | code |
| procedural | `noise` (value noise, fields, Poisson scatter) | code |
| 3d-prerender, heightmap-light | `sdf` (a small numpy raymarcher, orthographic or isometric), `shade.shade_mask` | code |
| reference-trace | `trace` (crop, mask, contour, key points, value bands, role snap), `mannequin.Mannequin` | an image + parameters |
| parametric-spec | `adapters.from_pxl` on a `scripts/pxl.py` YAML spec | YAML |
| paint-downscale | a high-resolution role buffer reduced by the raster core | code |

**Reference tracing** (`scripts/trace.py`, `references/trace.md`): for an element the library has no
rule for, or too complex to draw from rules (a body of 40 px or more in an unusual pose, an animal in
motion, large hands). Sources in order: a reference the user supplies; the code mannequin or a
primitive 3D render (licence-free, consistent across frames); a web photo or 3D render only if the
brief allows fetching, with the licence checked and the user asked first. Never another artist's
drawing or pixel art. The trace supplies proportion, pose and light; pixel decisions stay with the
maker. Guard: the IoU of the output's notan against the reference's (`trace.py score`).

Dependencies: Python 3.10+, numpy, Pillow, PyYAML; `rsvg-convert` for SVG layers only; scikit-image
optional through `uv run --with scikit-image`. Nothing downloads model weights.

## 14. Constructions: form from code that follows a drawing tutorial

A construction builds a subject's masks and named landmarks from one unit and a table of ratios, so
the maker chooses and decorates and does not design anatomy. First ones: `pixkit/head.py` (front-view
head and bust), `pixkit/hair.py` (hair on that head), with `pixkit/curves.py` (shapes from
through-points, light that follows a form). Recipe: `playbooks/bust-by-construction.md`; a finished
example to start from: `templates/bust.py`.

### 14.1 Why
- Every shape of every manual figure on record was a list of coordinates the maker typed or a
  randomised outline, and the proportions that decided the owner's verdict (eye height, lower face,
  jaw) were the maker's arithmetic on a prose rule. The checks measured none of it.
- A whole-pipeline review (2026-12-09) tested a parametric head with makers: at equal cost a Sonnet
  maker with it beat a Sonnet control in both blind showings and an Opus maker split with the best
  earlier bust. The owner still rejected every bust for its hair and for left-right differences, so
  hair became a construction too, and faces, features and clothes are mirrored about the face axis.
- The owner withdrew their own measurements as the canon and asked for what drawing tutorials teach.
  The head therefore follows the ball-and-cross method: a ball of radius r, the brow line through
  its centre, the sides cut at about 3/4 r, hairline and nose line 2/3 r above and below the brow,
  the chin one more third down, eyes a third of the way from brow to nose, the face five eyes wide
  (`classic`). An anime head keeps ball and cross and hangs the eyes below the line at half the
  head's height, with the nose halfway from that line to the chin and a small, almost pointed chin
  (`anime`). Hair follows the tutorials' order: a root point, a back mass outside the head, hair
  that stands off the skull, a front layer of locks that differ in width and curve.
- Guides are data. A person draws the ball and the cross and erases them; here they are rows and
  columns with names, drawn only on `guide-4x.png` and `check-4x.png` for looking.

### 14.2 Decisions
1. **Values no tutorial states are named choices** in `head.PRESETS`: the anime eye's size and
   spacing, the anime chin drop, how far hair stands off the skull, the sheen band's place.
2. **Light on hair is computed from its structure** (lock id, position along and across the lock):
   one sheen band that follows the dome and breaks into spikes down the strands, a shadow where a
   lock covers another, back and far side in shadow. Makers placed highlights where light could not
   reach; here a highlight can only appear where the band crosses a lock.
3. **No randomness.** Jittered strokes read as ragged edges, clean identical tapers as triangles.
   Variation comes from tables of locks (width, length, curve, end shape) written by design.
4. **Fringe and mouth are named styles**, because one form does not fit every character: fringes
   `swept`, `straight`, `curtain`; mouths `lips` (default) and `line`. The owner rejected a mouth
   with lifted ends (an emoji smile) and two dashes over a shadow (a moustache).
5. **Typed vector shapes stay a drawing method** for clothes, props and hair masses, now as curves
   through points (`curves.shape`); the form of head and body comes from the construction.

6. **Isometric props are solids drawn at the final size** (`pixkit/iso.py`: box, cylinder, prism;
   `templates/iso_prop.py`; `playbooks/iso-prop-by-construction.md`). In the first benchmark batch
   (2026-12-09) the owner failed a 48-px anvil made from a 3D render reduced by vote: the hammer and
   the anvil's direction were confusing and pixels were messy. Three causes, each now a rule or a
   property of the tool: the subject was 22 px of a 48-px canvas (the playbook orders objects and
   asks for a 55% share), iron lay on iron (touching objects differ by hue or two ramp steps), and
   the reduced render's edges were never cleaned (faces are filled per pixel, so edges are exact
   2:1 stairs and each face has one tone).
   The first rerun with solids overshot: the owner called it too simple and ugly, and corrected the
   failed anvil by hand instead (134 of about 900 pixels): diagonals made exact, loose pixels
   removed, the top one flat mid tone over a near-black side, the hammer darker than the face it
   lies on; the textured stump stayed. So the defect was the uneven diagonals and stray pixels, not
   the amount of detail or the size of the support, and the playbook now says so: natural
   proportions, a support with its own marks, strong steps between top and side, exact lines.
   A second hand edit by the owner (551 pixels, on a later rerun) showed what a trunk needs: the
   tones of the bark fall off across the cylinder and are woven where they meet (short vertical
   runs of each tone reaching into the next, "the idea of dithering with a bark texture"), the
   darkest colour serves as a last shadow, the base has roots, the outline takes each material's
   own dark, and a part that grows out of another is separated by a dark contact line. In
   `pixkit/iso.py`: `cylinder(weave=True)`, `Result.roots`, `Result.paint_outline`, `Result.contact`,
   a cast shadow two tones down.

7. **Growth on a form is clumps, not a band** (`pixkit/moss.py`). The owner passed the benchmark's
   mossy rock "barely": the moss, one smooth band along the top, was too simple next to the rock's
   planes. `moss.cap` builds cushions from tables (width, depth, rise, drips) with their own light
   and returns the shadow that seats them.

### 14.3 Limits
One view (front), two worked hairstyles (`hair.long_hair`, `hair.bob_hair`), one eye grid (14 x 12, for a ball of about
26 px), no ears drawn, no tilt. Pieces from one construction share a family look unless the maker's
own parts carry the variety. Other subject classes (small walking figure, rock, tree) have no
construction yet. Clothes are the weak part: the construction gives the torso's outline and the
maker draws the garment, and both makers of the first test drew flat ones.

### 14.4 Validation so far
2026-12-09, brief "bust of a young woman with a short bob and a hoodie", 128x128, one session each with
the playbook, no judge: an Opus maker (65k tokens) and a Sonnet maker (36k) each wrote a hairstyle of
their own with the constructions. The owner's reading: the two faces and hair are alike and hold the
level of the template; the Sonnet hoodie is worse, and the Opus hoodie is better without being good.
The same day's five points from the makers' reports are in the code: a second worked style, the
hair's own bookkeeping (`back`, `ends`, `front`), the neck under the clothes with an opening,
`neck_len`, a note when lashes sit on a hair tone, and checks as a numbered step of the playbook.

### 14.5 Exemplars: the owner's accepted pieces as starting points
`scripts/exemplar.py` keeps a finished piece the owner accepts as a letter grid with its palette in
the user scope (`<user>/exemplars/<name>/`: `grid.txt`, `legend.json`, `piece-1x.png`, `NOTES.md`);
`templates/from_exemplar.py` and `playbooks/from-an-exemplar.md` start a new piece from its rows.
Exemplars are the owner's own work and never enter the plugin.

Why (2026-12-09): after two procedural reruns of an isometric anvil, the owner corrected a piece by
hand twice (134, then 551 pixels) and, when the tool still could not match it, said to copy the
example, "organically, and not just by script". Started from that edit as a hand grid, with
generated texture forbidden and only its 14 colours, one Opus maker reproduced it exactly and made
two small hand changes; another kept the stump and drew a new object beside the owner's pixels in
the same manner. The same test showed the limit: the new object, an axe, came out as a knife (a head
in line with the haft). The exemplar had carried the manner and no knowledge of the object's form.
Two rules followed, both in the playbook: the maker writes the shape facts that separate the object
from its look-alikes, as coordinates, before drawing; and the object is read cold cut out of its
setting, because inside the piece the judge named the knife "axe, confidence 5" from the stump, and
alone "axe, confidence 3, second guess spear". With the facts written, the next run was named
"axe, confidence 5" alone, and the owner accepted it as the best the tool can do.

Constructions and exemplars divide the work: a construction blocks a form and lights it by rule; an
exemplar shows how this owner finishes one. Where the owner has corrected a piece, start from it.
Since 2026-12-09 the knowledge of a subject's form is a researched construction sheet (section 15);
the constructions of items 6 and 7 above and of 14.6 and 14.7 were written from single benchmark
pieces and are unproven (15.7, 15.8).

### 14.6 Clothes are drawn on a body
Three busts with a hoodie (2026-12-09): two flat ones, then one made after the playbook asked for the
garment's shape facts. The owner on the third: a long neck, a huge collar hole, and lines running
from the collar out of the picture ("were those meant to be the arms? ... not anatomically correct").
The shape facts had no body to refer to: the construction gave a torso outline only, and the
playbook itself had advised lowering the shoulders for a hood. `head.construct` now returns the
body's landmarks (`pit`, `shoulder_l/r`, `armpit_l/r`) and masks (`arm_l/r`, `chest`), the guide draws
them, and the clothes step places every part from them: the neck stays short, the neckline is
centred on the pit and small, a seam runs from a shoulder top to an armpit or is left out.

### 14.7 A small figure that walks
`pixkit/figure.py`, `templates/walk_sprite.py`, `playbooks/walk-sprite-by-construction.md`. The earlier
records of this subject (a tired knight, about 32 px, side view): a figure so hunched that it read as
a horse with its cape as a tail, feet that slid, a critique that redrew the pose. The construction
takes the pose out of the maker's hands: proportions in head units, a skeleton, and one function of
the cycle's position for the four phases of a step (contact, down, passing, up), so any frame count
samples the same walk; the lower ankle always stands on the ground row, which gives the bob; each
arm swings against its own side's leg; a mood is a set of angles (a tired walk is short steps, low
feet, a lean of 12 degrees and a hanging head, tested to stay taller than wide in every frame).
The head is one small hand grid moved with its joint; what hangs lags the step and may not trail
past the back foot. The maker dresses the parts; far limbs darker, near limbs lighter.


## 15. Construction sheets: how a subject is built, researched on demand

A construction sheet restates, from several drawing tutorials or references, how artists construct
one subject: one unit, the steps in drawing order, the landmarks parts are placed from, the shape
facts that separate it from its look-alikes, its variants, its light, the mistakes to avoid. When a
request involves a subject with no sheet, an agent researches it and stores one; the maker draws
from it. Format `skills/pixel-art/templates/construction-sheet.yaml`; sheets
`skills/pixel-art/constructions/`; code `scripts/pixkit/sheet.py`, `scripts/construction.py`;
procedure `playbooks/research-a-construction.md`, run by `agents/pixel-art-researcher`.

### 15.1 Why
- 2026-12-09, the owner's verdicts in order: the head and the hair, built by reading about ten
  tutorials and restating their steps as arithmetic on one unit, were "much better, no comparison".
  The constructions written the other way (an isometric prop, moss, a walking figure, the bust's
  clothes: section 14 items 6 and 7, 14.6, 14.7) each came from rerunning one benchmark piece three
  to five times and encoding the guessed cause of each rejection; the owner corrected two by hand
  and said of the last that it "would not pass". They encode guesses made from single pieces.
- The owner's decision: abandon the benchmark pieces as the measure, and do for every kind of
  subject what was done for the head: research how it is constructed, generically and when a
  request needs it (bodies, several different bodies, garments, landscapes, objects).
- So the research itself has to be something the plugin does, with a fixed output a weaker maker
  can follow, instead of something one session did once.

### 15.2 The sheet: fixed fields, numbers with a basis, steps that can be drawn
1. **Data, not prose.** A maker follows structure better than paragraphs, and the checker, the
   lookup and the sketch all read the same file. A sheet is one YAML file with fixed fields.
2. **Every number is a named value with a basis**: `sourced` (two or more independent sources
   state it), `choice` (one source or none does; the reason is written), `derived` (arithmetic on
   other values). Steps, landmarks, guides and prose refer to values by name. The checker rejects a
   digit in prose and any number in an expression other than 0, 1 and 2. This is what keeps "not
   stated" visible: on the head, the values no tutorial gave (an anime eye's size, the chin drop)
   were exactly the ones the owner later corrected, and they must not look like knowledge.
3. **Every step names the guides or landmarks that draw it**, in a small vocabulary (line, circle,
   ellipse, box, polygon, curve through points, mirrored or not). `construction.py sketch` draws
   them from the numbers, step by step and one panel per variant, so the owner can look at a sheet
   with no maker run. A step that cannot be drawn is advice; a sheet with more than half such steps
   is refused. This is the test that separates "clothes follow the body" from "a set-in sleeve's
   seam runs from the shoulder top to the armpit".
4. **A sheet may be drawn on another** (`base:`): a garment sheet takes the body sheet's unit, frame
   and landmarks, so every garment line starts and ends at a named point of a body (the owner's
   complaint about the hoodie of 14.6 was lines that belonged to no anatomy).
5. **Variants are sets of values** on the same steps (a heavy body, a child, a pine): the variant
   grid of the sketch shows whether a sheet really spans several bodies before any maker draws.
6. **The maker does not compute a proportion.** `Sheet.place(unit_px, origin, variants)` and
   `construction.py landmarks` give every landmark in canvas pixels; `sketch --over` lays the
   guides over a render, as `head.guide` does for the head.
7. **A sheet gives form, landmarks and where light falls.** It does not finish a surface: the owner
   rejected generated bark and patterned shading and accepted hand-placed pixels (14.5).

### 15.3 The research procedure: an agent and a playbook
Both, because they answer different questions. The playbook holds the procedure, so any session
with web tools can run it and a maintainer can read it. The agent definition gives it a fixed,
narrow context with web tools, which the maker does not have and should not: a maker that could
browse would spend its budget reading instead of drawing, and web text would enter the session
that writes code.
- **Several independent sources** per subject (different authors and sites), within a page budget
  (`research.max_pages`, default 8; `research.allowed: false` switches research off).
- **Read through the fetch tool with one fixed question** that returns the steps restated under
  fixed headings, with "not stated" where the page gives no number. Each page is read once; the
  answers are notes in a work folder outside any repository.
- **Table before sheet.** One row per quantity, one column per source. Nothing enters from memory;
  what the researcher believes and no page states can only become a choice. The anime eye line
  came out of seeing three readings side by side; a sheet written from memory hides that.
- **Reconcile in the open**: agreement is `sourced`; a difference is recorded under
  `disagreements` with the reading taken and why; a single source or none is a `choice`.
- **Stop** when every field is filled from two sources or marked as a choice, or the page budget is
  spent. With fewer than two usable sources nothing is stored and the piece is unresearched.
- **Never kept**: images, downloaded files, quoted sentences. A sheet carries no address, site,
  author or title; sources are `s1, s2, ...` with a few words on their kind. Addresses go to
  `<user scope>/constructions/private/<subject>.sources.yaml` (`construction.py add --sources`),
  and the checker refuses a sheet that carries an address or any name found in that private index.

### 15.4 Where sheets live and how a maker reaches them
- **Three scopes, like the library** (section 4): generic sheets ship in the plugin
  (`skills/pixel-art/constructions/`, made with the same procedure); a sheet researched during a user's session is written to the user scope
  (the plugin folder is read-only and replaced on update), or to the project scope when the
  subject is the project's own. For one subject, project wins over user over plugin.
- **The owner's sheets all ship** (2026-12-09): with `research.store: plugin` in the owner's config a
  researched sheet is stored in the checkout and committed, so the plugin knows more the more its
  owner uses it. Other users keep the default and their sheets stay theirs. An installed copy of
  the plugin ignores `plugin` (its folder is replaced on update).
- **Lookup by subject, whole sheet**: `construction.py find "<subject>"` matches the subject, title
  and aliases by whole words and prints the entire sheet with numbers filled in. No token budget:
  the review found that `lib.py query` at its documented budget loads zero or one rule (F12, F13),
  so knowledge delivered only through that query does not reach a maker. A sheet is one to two
  hundred lines and is read once per piece.
- **Who looks**: SKILL.md section 3 runs the lookup for each main subject before any drawing, and
  the maker's own definition repeats it (`--web no`), so a maker given only the skill and a brief
  ends up with the sheet in its context.
- **No sheet**: the session the user talks to starts `pixel-art-researcher`, then draws. A maker
  does not research. With no web access, or research switched off, the piece is drawn from shape
  facts the maker writes from its own knowledge and is marked `unresearched: <subject>` in
  `state.md` and the report, so nobody mistakes it for researched work. `find` exits 0 (sheets
  found), 2 (research can run) or 3 (it cannot), and logs the subject as asked for.
- **Coverage map**: `construction.py list` prints every subject with its state (sheet, sheet plus
  code, exemplar), scope, base, variants and open defects, then the subjects asked for and not yet
  covered. It is how an orchestrator, and the owner, see what the plugin knows.
- **Feedback into a sheet**: a maker reports a field it could not apply with `construction.py
  defect`; those lines print with the sheet and are read at its next research pass. An owner's
  verdict or edit goes under `owner_notes`, and an edit also becomes an exemplar (14.5).

### 15.5 Sheet or code
A sheet becomes a `pixkit` module only when the subject recurs, its landmarks are stable and a
maker's arithmetic is where errors enter. The head met all three (`pixkit.head`; `head-front` is
its sheet and a test holds the two together). For every other sheet the generic `pixkit.sheet`
already removes the arithmetic (landmarks in pixels, guides over the render), so no subject module
is written for a subject that has been drawn once.

### 15.6 The first set of sheets (2026-12-09) and what research can and cannot supply
Twelve sheets in `skills/pixel-art/constructions/`. `head-front` was transcribed by hand from
`pixkit.head` and the research record behind it, as the worked case. The other eleven were made by
seven unattended runs of the procedure (one to two sheets a run, five to eight pages each, 135k to
250k tokens and 7 to 17 minutes a run), not by hand:

| area | sheets | drawn on |
|---|---|---|
| body | `head-front`, `human-body-front` (ten builds, ages and few-head figures), `human-body-side`, `walk-cycle-side` (four key poses, three moods) | the walk on the side view |
| clothing | `clothing-on-body` (support and tension points, kinds of fold), `sleeved-top`, `hooded-top`, `trousers` | `human-body-front` |
| landscape | `broadleaf-tree`, `conifer-tree`, `boulder` | |
| object | `isometric-solids` (box, cylinder, props stacked from them) | |

Why these: the owner named bodies, several different bodies, garments, landscapes and objects; the
hooded top, the walk and the isometric solids are also the three subjects whose constructions of
section 14 needed checking against research (15.7).

What the runs showed about research itself:
- **Sources give form and order, rarely numbers.** Over the twelve sheets 29 values are sourced,
  524 are choices and 143 are derived. The figure in heads, the head's thirds, the 2:1 pixel line
  and the walk's timing are stated by several sources. For a rock, a tree or a garment the pages
  read agree on the steps and on what the parts are and state no size at all. So a step and a
  shape fact carry their own `sources`, the checker tells "the form is backed, every size is a
  choice" from "rests on choices alone", and the coverage map prints the three counts for every
  sheet. A sheet's sizes are the researcher's, visible as such, until pieces drawn from them are
  judged.
- **Most tutorial pages are pictures.** The fetch tool reads text; numbers that live in a
  diagram are lost. The playbook prefers pages that state counts in their text.
- **The sketch is the check that matters.** Every run corrected its sheet after opening the
  sketch (a pine that read as a pylon, inseams that crossed, a hood that rose as two ears, a
  sentence the numbers contradicted). The checker cannot see any of these.
- **What the format had to gain**, each from a run's report: tones on closed guides (`fill`),
  guides and landmarks for some variants only (`only`, `except`), sources on steps and facts,
  step panels for a chosen variant, a value set for one piece (`--set w=20`), a test that holds
  two views of one subject to each other (the side view had already drifted from the front).
- **Still missing**, known and left: expressions have no square root, loop or index (a tier of a
  conifer is written out five times; a walk's knee is solved outside the sheet); a second view
  cannot share values with the first except by repeating them; number words in prose pass the
  no-digit rule; light lines have no basis field; the lookup matches words, so a request must name
  the general kind of thing (the miss message says so).

### 15.7 The three constructions of section 14 against research
Changed only where a sheet contradicts the code on a point two sources state; the rest is listed.

**`pixkit/figure.py` against `walk-cycle-side` and `human-body-side`.**
- Agrees: the four phases and their order; the arm opposite the front leg forward; a foot always
  on the ground; the hip highest at passing; the feet about a third of the height apart at contact.
- Contradicted and changed: timing. The module gave each frame a fixed time, so a cycle of four
  frames ran twice as fast as one of eight, and a plain walk of six frames took 0.66 s. Two
  sources state twelve frames a step at twenty-four a second: one second a cycle. `MOODS` now
  holds `cycle_ms` and a frame lasts the cycle's time over the frame count (test added).
- Differs, not changed: the module's hip is lowest at contact; the sheet took "lowest just after
  contact" from three readings that disagree, and at 24 to 64 px the difference is under a pixel
  (the module's description, which claimed otherwise, now says what the code does). A six-frame
  cycle samples the walk evenly, where one source drops the two up poses. Legs are 41% of the
  height at 4.6 heads; the body sheet's few-head figures keep 45 to 48%, itself a choice.
- Unverified by research: every angle of every mood, the cloak.

**`pixkit/iso.py` against `isometric-solids`.**
- Agrees: every ground edge in runs of two pixels; a cube's height equal to its edges' pixel
  count; top lightest, the wall towards the light next, the other darkest; a cylinder's top an
  ellipse twice as wide as tall inside the top square; one flat tone a face.
- Differs, not changed: the module's near corner is two pixels wide; the sheet took three for a
  single prop (two sources) and records two as the reading for tiles (two sources), so the code
  holds one of two sourced readings. The module draws a dark contact line where a part leaves
  another; two sources warn against black between touching parts. That line came from the
  owner's own edit (14.2 item 6), which outranks a tutorial.
- Unverified by research: cast shadows, the woven wall, roots, rings, streaks, seams. They come
  from the owner's edits of one piece, and no page read covers them. Note that research confirms
  the geometry and the flat faces the owner called "too simple": what was missing there is
  finish, which is an exemplar's job (14.5), not a construction's.

**The clothes step of `playbooks/bust-by-construction.md` against `hooded-top`, `sleeved-top`,
`clothing-on-body`.**
- Agrees: the lowered hood is a roll on the shoulders that rises beside the neck, hides the
  neck's foot and meets in front at the pit of the neck; a set-in sleeve's seam runs from the
  shoulder top to the underarm; two drawstrings either side of the meeting point; folds start at
  the armpits; the neck stays short.
- Contradicted and changed: "the sleeve is the arm mask". Two sources per sheet draw the sleeve
  and the body's sides standing off the limb; the step now says so. The step also starts from
  the garment's sheet when there is one.
- Differs, not changed: the step mirrors the garment's left half, folds included; the sources
  warn against folds mirrored exactly. The owner asked for symmetry in busts, so this stays for
  the owner to decide.
- Unverified by research: every pixel number of the step (band thickness, neckline size, fold
  length); the hood's dark inside behind the neck.

`pixkit/moss.py` was not revisited: no sheet covers growth on a form.

### 15.8 Status of what came before
Nothing was deleted. The benchmark of six briefs (`skills/pixel-art/evals/bench/`, local) is
abandoned as the measure by the owner's decision of 2026-12-09; its runner stays. `pixkit.head` and
`pixkit.hair` stand as accepted.

**Removed on 2026-12-10, by the owner's decision:** `pixkit/iso.py`, `pixkit/moss.py` and
`pixkit/figure.py`, with their tests, the templates `iso_prop.py` and `walk_sprite.py` and the
playbooks `iso-prop-by-construction.md` and `walk-sprite-by-construction.md`. They were never passed
by the owner's look (the isometric-solids anvil was "too simple and ugly", the walking knight "would
not pass") and the first scene drawn under section 16 used no construction module at all. What
replaces them: the sheets `isometric-solids`, `walk-cycle-side` and `human-body-side` for the form;
the exemplar route (14.5) for the owner's finish on an isometric prop; the brush and the library rule
`texture/moss-cap-on-up-planes` for growth on a form. Sections 14 and 15.7 describe the modules as
they were; the code is in the history before this date.

### 15.9 Validation: one run a subject, the owner's look
No fixed benchmark. For a sheet, a maker draws one piece for a subject inside the sheet's range
that nobody has drawn or corrected, finding the sheet itself from the brief; `construction.py
proof` puts the sketch, the piece and the sheet's shape facts on one image for the owner. A piece
is not rerun to improve it. A rejection is a finding about a field of the sheet or about the
procedure, and the next check uses another subject. Results and verdicts are in the dated run log
kept outside the repository; until the owner has looked, every piece is unjudged.

First verdicts (2026-12-09), three pieces, one maker run each: an isometric workshop table from
`isometric-solids` and a child in T-shirt and trousers from `human-body-front`, `sleeved-top` and
`trousers` pass; a spreading tree from `broadleaf-tree` fails ("the limbs and leaves are too
artificial, only green balls; they do not look like leaves; no volume, no fill; not organic or
alive"; trunk and ground fine).

### 15.10 What the rejected tree changed
The maker's own report gives the cause: it had painted the sheet's guides. Each mass was the
sheet's ellipse with small discs on its rim, each tone the sheet's offset ellipse, every limb a
straight line from the one fork landmark. Three decisions follow.
1. **A sheet goes down to the smallest form that reads**, and says how the final outline departs
   from each guide. The tree sheet ended at the block-in masses because the researcher's brief
   said to leave leaf texture out; a maker paints what the last step leaves. The line between
   construction and finish (15.2 item 7) is now drawn lower: a sheet leaves out a way to generate
   texture, never the form of the parts (a leaf clump with its edge and its light, a fold, a
   plank). Light is given for the whole form first, then for its parts.
2. **A sheet hands over the library's finishing rules.** The rule library already held
   `form/canopy-from-valued-lobes`, which names "unioned ellipses, no big forms" as the failure,
   and no maker of the three ran a library query (the budgeted query delivers nothing: F12, F13).
   A sheet's `rules` field lists the entries that finish its subject at the pixel; the sheet's
   text prints them as one `lib.py show` command, a garment sheet adds its body's. The researcher
   picks them from `lib.py list --origin plugin` against each entry's SCOPE. So the division is:
   the sheet for form (researched), the library for finish (measured rules),
   an exemplar for this owner's manner (14.5).
3. **Guides are scaffolding, and the sheet says so** at the head of its steps.
`broadleaf-tree` and `conifer-tree` went through a second research pass on the gap (six more
pages): the crown is one filled dark body lit as a whole and broken into leaf clumps along its
rim and its light edges, limbs taper and fork in turn, and the spreading variant was repaired from
the maker's defect notes. The rejected piece was not redrawn; the next check is another tree.

The next check (a mature oak, another maker run, same day): the owner found the crown "very pretty
now", better than the tree of the free drawing of 16.1, so the reading taken there (the whole crown
lit first, clumps along the rim and the light edges) stands. The trunk passed as fine, with the free
drawing's trunk preferred: more natural and detailed, better lit, limbs better placed. That trunk was
measured and its form taken into the sheet as choices that say so (a Y fork below the foliage with
limbs that rise steeply, a trunk that widens into the fork and flares wide at the ground, tones
stepped across its width, the crown's shadow on its top, broken furrows and a knot); the piece
itself is kept as the exemplar `oak-trunk-y-fork` in the user scope for the manner. A piece the
owner prefers is evidence a sheet's choices may be measured from, as a tutorial's numbers are.

## 16. The session draws; judging is on request (2026-12-09)

### 16.1 What happened
The owner had one Fable session draw a 320x180 landscape (meadow, tree, rocks, mountains, clouds,
running horses, a sleeper under the tree) without the skill, then the same brief with the skill,
manual pipeline. Their verdict: grass, tree, background and person much better without the skill;
the skill's only good part was the rocks; horses and clouds a little better with it. They asked why.

What the two runs' own files show:
- **Free run**: the session first drew the whole scene as a vector illustration, then redrew it per
  pixel in one script of 777 lines, in about eight minutes; 181 colours, ordered dither in the sky,
  the sun's halo and the haze.
- **Skill run**: 44 minutes. The session orchestrated; makers on a weaker model drew in three fresh
  stages, each starting from an 18 KB `state.md` of measurements. Three blockouts were judged as
  1-bit silhouettes and five-level notans, two pair judgements decided nothing, the composition
  was locked. A rule list written before drawing ordered the lightness of everything (clouds over
  sky over mountains over meadow over tree and horses), so grass and foliage sat at L 0.18-0.50
  with low chroma: the canopy rule of the library reached that maker and could not help, the tones
  were already fixed low. Dither was off and colours capped (45). The stray-pixel detector treats
  specks in flat masses as defects. The maker noted that the mountains' outline was poor and that
  the lock forbade fixing it.
- The rocks came from the `boulder` construction sheet; the tree from the first `broadleaf-tree`
  sheet (15.10).
Model and process changed together in this comparison; their shares are not separated.

### 16.2 Decisions (the owner's, 2026-12-09)
1. **The session draws.** Whoever the user talks to draws the piece itself, whole, and revises it by
   looking at its own renders. A scene is solved complete and in colour from the first render; the
   composition may change at any time. No blockout stage, no silhouette gate, no lock.
2. **Judging is on request.** The blind read, the critique, the refine loop and the pair judge run
   only when the user asks. After shipping, the skill says in one line that they are available.
   Reason beyond cost: the judge has disagreed with the owner repeatedly (sections 14, 15), so a
   gate that blocks or steers a piece without the owner's wish steers it by the wrong taste.
3. **Sprite rules stay with sprites.** The value orderings held by a rule block, the colour cap and
   dither off apply to pieces of 32 px or less (and to sets that must match). A scene or
   illustration has free colour, dither where it serves, and value separation as something the
   maker looks at. Detectors are advice everywhere.
4. **The maker runs on the session's model** (`model: inherit`) and draws one whole piece when the
   session chooses to delegate; a piece is never cut into stages across makers.
What stays: construction sheets and their craft rules as knowledge to draw from (15), exemplars
(14.5), snapshots, patches once the user has seen a piece, hand ASCII for sprites and for faces.
`rounds.py ship` now ships the latest snapshot unless a pair judgement was run in the folder.

### 16.3 The first scene under these rules (2026-12-10)
The same landscape brief, drawn by one session of the strong model under section 16.2: sheets for the
tree, the boulder and the human body; no sheet for horse, cloud, mountain or grass (`unresearched`); one
script, five renders, about fifteen minutes (the free drawing took about eight, the staged pipeline
forty-four). The earlier two versions were opened only after shipping. Run folder:
`2026-12-10-meadow-new-process` under the analysis root's `briefs/` (`state.md` holds every verdict in the
owner's words, `compare/` the sheets shown to them).

The owner's verdict, over five rounds: lawn and landscape better; "good for the skill". So the open
question is answered for this brief: a strong model with the sheets and no ceremony is no longer worse
than the same model drawing freely. What the sheets gave is where the picture differed most from the free
one (the crown lit as one form, the boulder's planes). The scaffolding was not used: the script is plain
array code that calls `sheet.load(..).place(..)` and nothing else of `pixkit`.

What the owner rejected, and where each defect came from:
- **A sheet's default applied without looking at the scene.** The boulder's default view shows the top
  plane at about half the rock's height: "as if isometric" in a side-view meadow. Two boulders from the
  same values: "it seems only the size changes". The tree's flare ratios, measured on a tall trunk, met
  in the middle of a short one: "an hourglass".
- **Subjects with no sheet.** Mountains painted by giving each column to its nearest peak showed a seam in
  every valley; clouds as evenly spaced balls with one crescent each read as artificial.
- **No check for sense.** Snow on every peak, a level hat on a tilted face, far trunks short of their
  crowns: six of the owner's fifteen remarks were about how the place would be, not about pixels.
- **Over-correction, twice.** Told the cloud's balls were artificial, the session replaced them with one
  noise-lit volume ("more like a mass"); what had been rejected was the repetition, not the lobes. Told the
  peaks were all alike, it drew eleven mountains of nine kinds ("thrown there with no geological sense";
  "less sense than all the standardised mountains"). Variety has a floor and a ceiling: the instances of
  a subject differ in proportion, spacing, depth and where their shadow falls, and stay one kind.
- **A shadow judged by physics instead of by where it reads.** A contact shadow hugging the lit edge of a
  front lobe lies on the lobe behind, and reads as a shadow on top of the lit one.

### 16.4 What it changed
- **Sheets.** `boulder`: a `level` variant for rocks placed in a side-view scene, and two mistakes (a
  view from above inside a side view; two rocks from one set of values). `broadleaf-tree`: the widening
  into the fork takes a share of the bare trunk (`fork_flare_share`), the two sides of the base differ, the
  crown's shadow on the trunk thins out over `cast_fade`; two mistakes (the hourglass; a trunk short of
  its crown). Both carry the verdict in `owner_notes`. Not done: ranges on values (section 15), which
  would let a sheet hand out a different instance each time; the cloned boulders show it is needed in any
  scene, not only for a row of trees.
- **Library.** Eight rules from the run: `form/cloud-lobes-uneven-and-inside`,
  `shading/cloud-shadow-far-side-varied`, `depth/mountain-range-one-family`,
  `form/overlapping-forms-whole-not-by-column`, `form/instances-own-proportions-one-kind`,
  `perspective/prop-top-plane-from-scene-view`, `texture/field-tone-patches-large-and-rare`,
  `process/scene-plausibility-pass`. The older cloud rule stands (the owner: "the library is right, it only
  needs these details") and points to the new ones.
- **Procedure.** `SKILL.md` section 3 and `playbooks/prop-or-scene-by-hand.md`: an exemplar of a part is
  opened before that part is drawn (the trunk the owner had preferred was on file and was not opened); a
  sheet's view and values are taken from the scene; a scene ends with one walk for sense; and part C,
  after the verdict: the cause is found before anything changes, only the named element changes (each
  element on its own seeded stream, a pixel diff against the shipped render), a change the owner calls
  risky is shown beside the piece and not folded into it, and a fix is encoded in a sheet only after the
  owner accepts it.
- **Still open.** Cloud, mountain and horse have no sheet: the rules above hold the owner's words, not
  researched construction. No element of the last round was judged one by one. The comparison was one
  brief; `pixkit`'s layer and role scaffolding went unused in it, which is evidence toward thinning it
  for scenes and not yet a decision.

## 17. By hand first; PixelLab is an option (2026-12-10)

### 17.1 The decision
The owner, 2026-12-10: PixelLab is not to be the main method; it stays only as an option. Until then
the design made PixelLab the generator whenever it was connected (section 1) and the manual pipeline
the path taken without it. The entry skill described PixelLab mode first; a session with PixelLab
tools and no saved choice asked which pipeline to use; the report line named a hand-drawn piece by
what it lacked ("Made without PixelLab: no token"); and tilesets, characters in several directions
and asset sets had PixelLab playbooks only.

### 17.2 What changed
- **Routing** (section 2). `mode` defaults to `manual`. With no config file the resolver answers
  `manual` whether or not PixelLab tools are connected (it used to ask when they were). PixelLab is
  reached by the request ("with PixelLab") or by a saved `mode: pixellab` or `ask`.
- **Report lines.** `Made by hand by the pixel-art skill.` replaces "Made without PixelLab: user chose
  manual" and "Made without PixelLab: no token". The fallback line still names PixelLab, because there
  it was wanted.
- **Entry skill.** Section 0 states the default and the resolver. The PixelLab instructions moved to a
  section 9 at the end, read only when the resolver answers `pixellab`. Sections 1-8 keep their numbers.
- **Playbooks.** `INDEX.md` lists the by-hand recipes first and the PixelLab ones in a table of their
  own, each with its by-hand counterpart. New: `animation-by-hand.md` (a sprite that moves or turns)
  and `tiles-by-hand.md` (a repeating tile, an autotile set, an isometric tile, a parallax strip).
  `asset-set.md` is now the by-hand recipe, with the PixelLab variant as its last part.
  `character-8dir-walk.md` was renamed `character-8dir-walk-pixellab.md`. In `refine-my-image.md` a
  content defect (a face, a hand) is redrawn by hand as a declared round, with the user's yes; inpaint
  is the route only when PixelLab was asked for.
- **Setup** is optional: nothing has to be chosen to draw by hand. It saves another default and
  connects PixelLab.

### 17.3 What it did not change
The PixelLab code, templates, call cap and playbook steps (section 12); the manual process of section
16; the config keys (a saved `mode: pixellab` still means what it said).

### 17.4 Open
- The two new playbooks put together tools and references that already existed (the `walk-cycle-side`
  and body sheets, per-frame layers, `frames.py`; the `pxl.py` tile, tileset and scene kinds,
  `Piece(kind="tile")`). Neither has been run on a piece the owner judged.
- No sheet covers a walk seen from the front or the back, a run or a creature's gait. A character
  that walks in 8 directions by hand is researched for those, or marked `unresearched`.
- The measurements of sections 1 and 11.5 (a PixelLab sheet of 32 px characters judged far better
  than the skill's own; the small manual class below its quality floor) were not repeated after
  section 16.

## 18. The user gets the piece, not the folder (2026-12-10)

### 18.1 What was wrong
The owner, 2026-12-10: the skill produces a folder full of files, which is inconvenient for someone who
only asked for a piece. A request for one icon left `./pixel-art-work/<date>-<slug>/` with the sources,
the rounds and, in `final/`, the icon at 1x beside its 4x, grid, values and silhouette views, under the
name the script gave it (often `piece`). The piece existed, but the user had to know where to look and
which of the files it was. Setup asked two questions (pipeline, scope) and could change nothing about this.

### 18.2 Decisions
1. **Two places with two jobs.** The work folder is the workshop: it is what lets the skill change a
   piece later (sources, patches, rounds), so it stays, whole. The export folder holds only finished
   pieces, flat, one to three files each, named after the piece. `rounds.py ship` ends by exporting
   (`export.py`), so every playbook that ships delivers without a new step; `--no-export` is for a
   unit that is not the piece (one direction of a character).
2. **Defaults: `./pixel-art/` for finished pieces, `./pixel-art-work/` for work folders.** Both inside
   the folder the session works in, because Claude Code asks before writing outside it and a piece is
   many small edits: a work folder in the user's data folder (`work_dir: user`) is offered, not the
   default. A dedicated export folder and not the working folder itself, so a repository's root does
   not fill with images and a name can only collide with another piece of ours.
3. **The work root ignores itself.** The first time `work.py` makes the configured root it writes a
   `.gitignore` holding `*`: "work folders stay out of git" (section 10, decision 3) then holds without
   touching the project's own ignore file. A folder the user names for a piece gets none.
4. **A still gets the asset and a zoomed copy; an animation its sheet and a GIF.** A 16 px PNG is the
   asset and is a dot in a file manager, so the default scales are `1` and `preview` (the smallest
   integer scale whose long side reaches 512 px). Formats are per kind of piece (the table in
   `export.py`): `gif` and `frames` mean nothing for a still and are skipped without a note.
5. **Formats: png, jpg, webp, gif, aseprite, frames.** PNG and GIF by default. JPG is lossy and has no
   transparency: it is flattened on `output.background` at quality 95 without chroma subsampling, never
   written for an animation, and both skills say what it costs. WebP is lossless; the animated one is
   written with every frame whole and read back, because libwebp dropped the transparency of a
   3-colour clip when frames were stored as differences (seen 2026-12-10, Pillow 13).
6. **Aseprite files are written by our own code** (`pixkit/aseprite.py`, from the published file
   format specification, read 2026-12-10): RGBA, one compressed cel per layer and frame, frame times, a
   palette, a tag for an animation. Layers come from the owner maps the render already had (which layer
   shows each pixel), now saved for every frame and kept in the round: each layer gets the pixels it
   shows, the hand patches a layer of their own, so the layers always compose to exactly the shipped
   frame. What one layer hides of another is not in the file. An imported image is one layer.
7. **A name is never taken from a file this work folder did not write.** `exports.json` in the work
   folder records what it exported; a name in use by anything else becomes `<slug>-2`. Files a re-export
   no longer makes (a format dropped) are left where they are: they are the user's now.
8. **Where a relative path starts depends on who set it.** A project's config is shared, so its
   relative folders start at the project root; a user's config follows the user, so its folders (and
   the defaults) start at the folder the session works in. That folder is written to `work.json` when
   the work folder is made, because by the time a piece ships the shell is often inside the work folder.
9. **Setup asks, config changes.** Setup is the first-run path: `doctor.py` proves the machine can draw
   (a test piece through render, snapshot, ship and every export format, in a temporary folder), then
   four questions with a recommended answer each, then the scope, and only answers that differ from the
   value in force are written. Config is the lookup-and-change path for one key at a time, driven by
   `mode.py keys`, so the two skills and the scripts describe the keys from one place.
10. **Settings are defaults, not locks.** A request may name another folder or format for one piece
    (`export.py --to --formats --scales --name`); the entry skill says so in its section 2.

### 18.3 What it did not change
`final/` in the work folder (the bench and the PixelLab playbooks read it), the manifest format, the
rounds and the judge. Work folders made before keep working: with no `work.json` the exported name is
the folder name without its date.

### 18.4 Open
- The Aseprite writer is checked against the specification's layout and by a reader of our own
  (`aseprite.read`, used in the tests and by the doctor). No file has been opened in Aseprite or
  LibreSprite yet: neither is installed on the maintainer's machine.
- Tilemaps, groups, indexed colour mode and slices are not written; a tileset exports as an image.
- An asset set exports each asset flat under its sub-folder's name; a set-level export (one atlas, one
  folder) is not built.
- `output.open` (show the export folder in the file manager after a ship) was considered and left out:
  the report prints the full paths, and a window opening unasked is its own inconvenience.
