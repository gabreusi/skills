---
name: pixel-art-library
description: Query the pixel-art craft library before making pixel art. Returns only the scoped craft rules and method guides that fit the asset (kind, view, size, palette size, materials, motion, style), with a token estimate and the gaps where evidence is missing. Use whenever generating or revising pixel art.
disable-model-invocation: true
---

# pixel-art-library

One-rule entries, each with its measured scope, its numbers, 1-3 pieces of evidence described in
words and its failure modes. Load only what fits.

All commands run from this folder: `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA} uv run scripts/lib.py <command>`.
`${CLAUDE_PLUGIN_DATA}` is filled in by Claude Code only; in any other agent it expands to nothing and
`lib.py` finds the user's data folder itself.
The pixel-art skill calls it by path; this skill is user-invoked only (`pixel-art-library`).
Queries merge the plugin's entries with the user's and the project's local rules (`local/...` ids)
and leave out entries those scopes disabled; see `scripts/lib.py --help`.

## 1. Name your needs before drawing
Decide the facets first: `--kind`, `--view`, `--size` (subject WxH in px; the canvas for a scene),
`--colors` (palette size), `--material` (comma list), `--motion`, `--style`, optionally `--light` and
`--method`. Unknown values fail with the list of known ones (vocabulary: data/vocab.yaml). A part of a
figure measured on its own (an eye) is queried alone: `--element eye --size <the eye's WxH>`; such a
query loads only that part's rules. `--style anime` ranks the manga-style face and hair rules first.

## 2. Query
```
uv run scripts/lib.py query --kind prop --view isometric --size 32x32 --colors 16 --material wood,metal
```
The load plan lists, in order:
- ALWAYS: the universal rules. They hold for every piece, whatever its kind, view, material, size or
  palette, so they are in every plan and no budget cuts them: load and apply all of them. One thing
  sets an always rule aside: the user explicitly asking for the opposite (identical stamped shapes as
  a style, a clear-air colour under water, a deliberately crooked figure). Then do what the user asks
  and name the rule in your report. A request that is merely silent about a rule does not set it aside.
- DECISIONS: what this kind of asset requires (silhouette, ramps, light, outline...) and which entries
  answer each one, or GAP.
- ENTRIES: ranked by facet match and scope fit, trimmed to the budget (default 12000 text tokens).
- METHODS: the primary generation method and hybrids. Load the primary guide; others on demand.
- IMAGES: the images of your own local rules worth opening, at most 6. The plugin's rules carry
  their evidence as text (the `SEE` lines).
- PARTS: rules measured on a part of the figure (an eye 8-24 px), not loaded in a whole-figure query,
  with the command to query each part at its own size. Run it when you draw that part.
- COVERAGE: GAP and THIN lines for requested facets with little evidence.
Then load the bundle with the `NEXT` line it prints: `uv run scripts/lib.py show <ids...>`.

## 3. Check every rule's scope before you use it
(An always rule has no scope to check: its `CHECK` line is how to look for the mistake on any subject,
and its `NOT FOR` line names the few cases it does not cover.)
Each entry starts with `SCOPE` (palette size, subject size, view, material, kind) and `NOT FOR`.
Compare them with your piece before applying the rule. A rule measured on a 2-color piece is noise
in a 24-color piece; facets drawn for a 130-px iceberg are wrong on a 9-row slab. Lines marked
`stretched` in the plan were measured outside your size or palette: test them on screen first. In a
scene, `element rule` lines (a campfire, a barrel) apply to that element at the size in their SCOPE,
not to the canvas; for a large or complex element run a second query for it alone. Drop a rule that
does not fit, even if the query returned it.

## 4. Use numbers and crops correctly
- A number marked `target` is a goal and one marked `guard` a threshold to stay clear of; the rest
  were measured. Counts (steps, run lengths, frame counts) transfer best. Metric shares carry a
  caveat about their cutoff.
- A `SEE` line is the evidence, in words: what the piece the rule was measured on shows, with its
  rows, columns and sizes.
- To count pixels in an image of yours: `uv run scripts/lib.py view <image> --zoom 8 --grid` (red
  line every 8 px).
- `+ascii example` in a plan means `show` prints an EXAMPLE under the rule: a small 1x crop as letters
  that rise with value (the legend gives each letter's OKLab L and hue; `.` is transparent). Read the
  `SHOWS:` line first: it names the rows, columns and letters where the technique is. Panels labelled
  `STEP n`, `FRAME n (ms)` or `WRONG`/`RIGHT` share one legend; in a diff panel `-` is a pixel unchanged
  from the panel before, so the letters left are the change the step teaches. Copy the pattern at your
  own size and palette, never the pixels.
- Open at most the images the plan lists.

## 5. Gaps
A GAP or THIN line means the library has little or no scoped evidence for that facet. Decide from
general craft, test on screen, and say in your report which decisions had no evidence. Do not fill a
gap by stretching a rule from another scope.

## 6. Always
- Before you call a piece finished, run the `CHECK` of every ALWAYS rule on it, each thing cut out and
  enlarged; the critic gets those rule ids first.
- Render early at 1x and zoomed; revise any decision that fails on screen.
- The main figure is drawn by hand on the grid; settings can be generated (see the method guides).
- A separate critic reads the image before the concept (`process/critic-questions`).

## Maintenance
`check`, `build`, `gaps`, and what needs the analysis folder (`stale`, `trace`, `assets`): see DESIGN.md.
