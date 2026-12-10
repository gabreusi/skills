---
# One candidate rule from a study (playbooks/study-a-piece.md). Copy, fill every <...>, delete these
# comment lines, then `lib.py related` and `lib.py add`. Vocabulary: pixel-art-library/data/vocab.yaml.
# Keep it short: the rendered entry should stay under about 350 tokens (`add` refuses above 420).
id: local/<topic>/<slug>                  # topic: one of the vocabulary topics; slug: what the rule does
type: rule                                # rule | anti-pattern (an anti-pattern also needs `check:`)
title: <the rule in one line, a measurable property and its range>
origin: <user|project>
provenance: {kind: study, piece: <piece slug, no path>, date: <YYYY-MM-DD>, pieces: <how many studied pieces it held on>}
scope:                                    # measured, never wider than the pieces show
  kind: [<kind>]
  view: [<view>]                          # or any, only when the rule does not depend on the view
  material: [<materials present>]         # or any
  colors: [<min>, <max>]                  # one piece: about 0.75x to 1.33x its count after the JND merge
  size: [<min>, <max>]                    # one piece: about 0.75x to 1.33x its subject's long side
  not_for:
    - <a case the piece cannot show, where the rule would be wrong>
topic: [<topic>, <second topic if any>]
numbers:
  - v: "<a measured number with its unit, e.g. 4 steps per ramp, median L step 0.07>"
    from: "study.py measure, <piece slug>"
    basis: measured
    caveat: "<one piece; raise or narrow with the next study>"   # keep while pieces is 1
evidence:
  - sheet: study/<piece slug>
    src: <library/pieces/<slug>.png in the user scope; the bare file name in the project scope>
    look: "<what is visible and its numbers: the technique, which part, how many px, which ramp; no grid, no coordinates list, at most 3 hex values>"
sources:
  - id: study/<piece slug>
    sha256: "<sha256 of the 1x piece>"
art: <generic, no names or titles: "pixel art the user made", "a PixelLab sprite", "a piece the user studied">
failure_modes:
  - "<what goes wrong when the rule is applied outside its scope or overdone>"
---
<The rule in one or two sentences, in your own words: the technique and the number, when to use it.>
